#!/usr/bin/env python3
"""Malaysia: Customs Duties Order (PDK, the MFN tariff) from the Royal Malaysian Customs HS Explorer (ezhs.customs.gov.my).

The public tariff page is one HTML table: HEADER (4 digits), SUB (2), ITEM (4), UNIT, DESCRIPTION, IMPORT RATE,
EXPORT RATE, TRQ, SST (sales tax), EXCISE, CESS 1-3. Rows without an item number are headings or grouping rows
("- Horses :"); their text becomes the path of the lines beneath them. The link to the page carries a token that
changes, so it is read from the home page each run.

Writes data/my-tariff/headings.json:

  {"source", "file", "updated", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.00.00", "desc": "...", "path": [...], "unit": "kg", "rate": "0%", "sst": "10%",
       "excise": "", "export": "", "duty": "0"}]}}}
"""
import html
import json
import os
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

HOME = "https://ezhs.customs.gov.my/"
EU = Path(__file__).resolve().parent.parent / "data" / "eu-tariff" / "headings.json"
OUT = Path(os.environ.get("MY_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "my-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
CELL = re.compile(r"<td[^>]*>(.*?)(?=<td|$)", re.S)
COLS = ("head", "sub", "item", "unit", "desc", "rate", "export", "trq", "sst", "excise", "cess1", "cess2", "cess3")


def get(url, timeout=600):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def text(cell):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", cell))).strip()


def duty_number(rate):
    r = (rate or "").strip().lower()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*%", r)
    if m:
        return m.group(1)
    return "0" if r in ("free", "exempt") else ""


def parse(page):
    tbody = page[page.find("<tbody"):]
    out, path, cur = {}, [], None
    for row in ROW.findall(tbody):
        cells = [text(c) for c in CELL.findall(row)]
        if len(cells) < 6:
            continue
        r = dict(zip(COLS, cells + [""] * (len(COLS) - len(cells))))
        h4 = re.sub(r"\D", "", r["head"])
        if len(h4) != 4:
            continue
        desc = r["desc"]
        dashes = re.match(r"^((?:-\s*)*)", desc).group(1)
        lvl = dashes.count("-")
        clean = desc[len(dashes):].strip().rstrip(":").strip()
        h = out.setdefault(h4, {"desc": "", "lines": []})
        if h4 != cur:  # a new heading: its first row without a tariff number is the heading text
            cur, path = h4, []
            if not r["item"] and not r["sub"]:
                h["desc"] = clean.rstrip(".")
                continue
        if not r["item"] or not (r["rate"] or r["sst"]):
            if lvl == 0 and not r["sub"] and not h["desc"]:
                h["desc"] = clean.rstrip(".")
            else:
                path = [p for p in path if p[0] < lvl] + [(lvl, clean)]
            continue
        digits = h4 + re.sub(r"\D", "", r["sub"]).ljust(2, "0") + re.sub(r"\D", "", r["item"]).ljust(4, "0")
        ln = {"code": f"{digits[:4]}.{digits[4:6]}.{digits[6:8]}.{digits[8:10]}", "desc": clean,
              "path": [p[1] for p in path if p[0] < lvl], "unit": r["unit"], "rate": r["rate"]}
        for k in ("sst", "excise", "export", "trq"):
            if r[k]:
                ln[k] = r[k]
        ln["duty"] = duty_number(r["rate"])
        h["lines"].append(ln)
    return {k: v for k, v in sorted(out.items()) if v["lines"]}


def main():
    home = get(HOME, 120)
    m = re.search(r'href="(public-tariff\?tariff=UERL[^"]+)"', home)  # base64 of "PDK..."
    if not m:
        sys.exit("PDK tariff link not found on the HS Explorer home page.")
    url = HOME + html.unescape(m.group(1))
    heads = parse(get(url))
    if EU.exists():  # most headings have no text row in the HS Explorer table; HS heading texts are the same everywhere
        eu = json.loads(EU.read_text(encoding="utf-8")).get("headings", {})
        for k, v in heads.items():
            if not v["desc"] and eu.get(k, {}).get("desc"):
                v["desc"] = eu[k]["desc"]
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"{len(heads)} headings, {lines} lines")
    if len(heads) < 1150 or lines < 8000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": HOME, "file": url.split("&")[0], "updated": "", "fetched": fetched,
           "note": "Royal Malaysian Customs HS Explorer, Customs Duties Order (MFN). Import rate as published; SST "
                   "(sales tax) and excise shown where listed. FTA rates (ATIGA, RCEP, CPTPP and others) are separate "
                   "schedules and not included.",
           "headings": heads}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

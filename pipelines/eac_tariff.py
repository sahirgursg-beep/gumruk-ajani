#!/usr/bin/env python3
"""East African Community (EAC): Common External Tariff 2022 version, as republished by the Kenya Revenue Authority.

One tariff for Burundi, DR Congo, Kenya, Rwanda, Somalia, South Sudan, Tanzania and Uganda. KRA publishes the
consolidated CET PDF (updated after each EAC Gazette); the newest file on its site is used (by Last-Modified).

Schedule 1 gives each 8-digit tariff number with unit and rate (0, 10, 25 or 35 %); sensitive items are marked SI
there and their rates (often "75% or $345/MT whichever is higher") are in Schedule 2. Country-specific stays of
application and remissions announced in the yearly EAC Gazette are not included.

Writes data/eac-tariff/headings.json:

  {"source", "file", "updated", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.30.00", "desc": "...", "path": [...], "unit": "kg", "rate": "35%", "sensitive": true,
       "duty": "35"}]}}}
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from email.utils import parsedate_to_datetime
from pathlib import Path

SEARCH = "https://www.kra.go.ke/component/search/?searchword=common%20external%20tariff"
SEARCHES = (SEARCH, "https://www.kra.go.ke/component/search/common")
BASE = "https://www.kra.go.ke"
OUT = Path(os.environ.get("EAC_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "eac-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"

HEAD = re.compile(r"^\s{0,6}(\d{2})\.(\d{2})\s{2,}(\S.*)$")
ROW = re.compile(r"^\s*(?:(\d{2}\.\d{2})\s+)?(\d{4}\.\d{2}\.\d{2})\s+(-*)\s*(.*)$")
UNIT = re.compile(r"^(?:kg|u|l|m|m2|m3|g|2u|1000u|kg/l|carat|pa|kWh|1000kWh|m²|m³|gi F/S|kg N|kg P2O5|kg K2O|ct/l)$", re.I)


def get(url, timeout=600, method="GET"):
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method=method)
    return urllib.request.urlopen(req, timeout=timeout)


def duty_number(rate):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*%", (rate or "").strip())
    if m:
        return m.group(1)
    return "0" if (rate or "").strip().lower() in ("free", "0") else ""


def split_cells(rest):
    return [p for p in re.split(r"\s{2,}", rest.strip()) if p]


def parse_schedule1(text):
    out, groups, last, head = {}, [], None, None
    for raw in text.splitlines():
        if not raw.strip() or "COMMON EXTERNAL TARIFF" in raw or re.search(r"Tariff No\.|Unit of|Quantity\s*$", raw):
            continue
        m = ROW.match(raw)
        if m:
            heading, code, dashes, rest = m.groups()
            h4 = code.replace(".", "")[:4]
            if h4 != head:
                head, groups = h4, []
                out.setdefault(h4, {"desc": "", "lines": []})
            cells = split_cells(rest)
            lvl = len(dashes)
            groups = [g for g in groups if g[0] < lvl]
            if len(cells) >= 3 and UNIT.match(cells[-2]):
                desc, unit, rate = " ".join(cells[:-2]), cells[-2], cells[-1]
            elif len(cells) >= 2 and (cells[-1] in ("SI",) or re.search(r"\d\s*%|Free", cells[-1])):
                desc, unit, rate = " ".join(cells[:-1]), "", cells[-1]
            else:
                last = None
                continue
            if heading and not out[h4]["desc"]:
                out[h4]["desc"] = desc
            ln = {"code": code, "desc": desc.rstrip(":"), "path": [g[1] for g in groups], "unit": unit.lower(), "rate": rate}
            out[h4]["lines"].append(ln)
            last = ln
            continue
        hm = HEAD.match(raw)
        if hm:
            head, groups, last = hm.group(1) + hm.group(2), [], None
            h = out.setdefault(head, {"desc": "", "lines": []})
            h["desc"] = h["desc"] or split_cells(hm.group(3))[0]
            last = ("head", head)
            continue
        s = raw.strip()
        indent = len(raw) - len(raw.lstrip())
        if isinstance(last, dict) and re.search(r"(?:\bor|USD|\$)\s*$", last["rate"]):
            tail = [c.group(0) for c in re.finditer(r"\S+(?: \S+)*", raw) if c.start() >= 95]
            if tail:  # a compound rate continues under itself ("25% or" / "USD 200/MT")
                last["rate"] = (last["rate"] + " " + " ".join(tail)).strip()
                raw = raw[:95]
                s = raw.strip()
                indent = len(raw) - len(raw.lstrip())
                if not s:
                    continue
        if s.startswith("-") and indent > 12:  # a grouping row
            lvl = len(re.match(r"-+", s).group(0))
            groups = [g for g in groups if g[0] < lvl] + [[lvl, s.lstrip("- ").rstrip(":")]]
            last = groups[-1]
            continue
        if indent > 12 and indent < 70 and last is not None:  # description continues
            piece = split_cells(s)[0]
            if isinstance(last, dict):
                last["desc"] = (last["desc"] + " " + piece).rstrip(":")
            elif isinstance(last, tuple):
                out[last[1]]["desc"] += " " + piece
            else:
                last[1] = (last[1] + " " + piece).rstrip(":")
    return out


def parse_schedule2(text):
    """{tariff number: rate text} for sensitive items."""
    rates, last = {}, None
    for raw in text.splitlines():
        m = ROW.match(raw)
        if m:
            cells = split_cells(m.group(4))
            last = None
            if len(cells) >= 2 and re.search(r"\d\s*%|\$|US\s?\$", cells[-1]):
                rates[m.group(2)] = cells[-1]
                last = m.group(2)
            continue
        if "COMMON EXTERNAL TARIFF" in raw or re.search(r"\bRate\s*$|Tariff No\.|Heading", raw):
            last = None
            continue
        if last:  # a piece of the rate printed under it ("whichever is higher"), right of the description
            for c in re.finditer(r"\S+(?: \S+)*", raw):
                if c.start() >= 60 and not c.group(0)[0].isdigit():
                    rates[last] = (rates[last] + " " + c.group(0)).strip()
    return rates


def parse(text):
    i = text.rfind("SENSITIVE ITEMS")
    s1, s2 = (text[:i], text[i:]) if i > len(text) // 2 else (text, "")
    heads = parse_schedule1(s1)
    sens = parse_schedule2(s2)
    for h in heads.values():
        for ln in h["lines"]:
            if ln["rate"] == "SI" or ln["code"] in sens:
                ln["sensitive"] = True
                if ln["code"] in sens:
                    ln["rate"] = re.sub(r"\s+", " ", sens[ln["code"]])
                elif ln["rate"] == "SI":
                    ln["rate"] = ""
            ln["duty"] = duty_number(ln["rate"])
        for k in ("desc",):
            h[k] = re.sub(r"\s+", " ", h[k]).strip().rstrip(".")
    return {k: v for k, v in sorted(heads.items()) if v["lines"]}


def newest_pdf():
    cands = set()
    for page in SEARCHES:  # KRA's search pages list different subsets of its CET files
        try:
            html = get(page, 120).read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            continue
        cands |= set(re.findall(r'href="(/images/publications/[^"]*cet-2022-version[^"]*\.pdf)"', html, re.I))
    cands = sorted(cands)
    best = None
    for c in cands:
        try:
            lm = get(BASE + c, 60, "HEAD").headers.get("Last-Modified")
            when = parsedate_to_datetime(lm) if lm else None
        except Exception:  # noqa: BLE001
            when = None
        if when and (best is None or when > best[1]):
            best = (BASE + c, when)
    if not best:
        sys.exit(f"No CET PDF found among {cands}")
    return best


def main():
    url, when = newest_pdf()
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "cet.pdf"
        pdf.write_bytes(get(url).read())
        text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")
    heads = parse(text)
    lines = sum(len(v["lines"]) for v in heads.values())
    sens = sum(1 for v in heads.values() for ln in v["lines"] if ln.get("sensitive"))
    blank = sum(1 for v in heads.values() for ln in v["lines"] if not ln["rate"])
    print(f"{url} ({when:%Y-%m-%d}): {len(heads)} headings, {lines} lines, {sens} sensitive, {blank} without a rate")
    if len(heads) < 1150 or lines < 5000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": SEARCH, "file": url, "updated": f"{when:%Y-%m-%d}", "fetched": fetched,
           "note": "EAC Common External Tariff 2022 (Burundi, DR Congo, Kenya, Rwanda, Somalia, South Sudan, "
                   "Tanzania, Uganda), consolidated by the Kenya Revenue Authority. Sensitive items carry their "
                   "Schedule 2 rate. Country-specific stays of application, remissions, VAT, excise and the import "
                   "declaration / railway levies are not included.",
           "headings": heads}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

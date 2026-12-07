#!/usr/bin/env python3
"""South Africa (SACU): Schedule No. 1 Part 1 of the Customs and Excise Act - ordinary customs duty.

The Southern African Customs Union (South Africa, Botswana, Eswatini, Lesotho, Namibia) applies one common external
tariff; SARS publishes it as a PDF, updated with each amendment. Read with `pdftotext -layout`.
Writes data/za-tariff/headings.json:

  {"source", "updated", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10", "cd": "7", "desc": "Metal furniture of a kind used in offices", "path": [...],
       "unit": "kg", "general": "20%", "eu_uk": "free", "efta": "free", "sadc": "free", "mercosur": "18%",
       "afcfta": "8%", "duty": "20"}]}}}

duty is the General rate as a number when it is ad valorem ("0" for free), else empty; the text columns keep
specific and compound duties as printed. VAT (15%), excise, anti-dumping (Schedule 2) and permits are not included.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

URL = "https://www.sars.gov.za/legal-lprim-ce-sch1p1chpt1-to-99-schedule-no-1-part-1-chapters-1-to-99/"
INDEX = "https://www.sars.gov.za/legal-counsel/primary-legislation/schedules-to-the-customs-and-excise-act-1964/"
OUT = Path(os.environ.get("ZA_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "za-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
COLS = ("general", "eu_uk", "efta", "sadc", "mercosur", "afcfta")

HEAD = re.compile(r"^(\d{2})\.(\d{2})\s{2,}(\S.*)$")
ITEM = re.compile(r"^(\d{4}\.\d{2}(?:\.\d{2})?)\s+(?:(\d)\s+)?(?:(-+)\s+)?(\S.*)$")
DATE = re.compile(r"Date:\s*(\d{4}-\d{2}-\d{2})")


def duty_number(general):
    g = general.strip().lower()
    if g == "free":
        return "0"
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)%", g)
    return m.group(1).replace(",", ".") if m else ""


def parse(text):
    out, head, groups, last, cont = {}, None, [], None, False
    dates = DATE.findall(text)
    for raw in text.splitlines():
        line = raw.rstrip()
        s = line.strip()
        if not s:
            cont = False
            continue
        m = HEAD.match(s)
        if m and not ITEM.match(s):
            head = m.group(1) + m.group(2)
            h = out.setdefault(head, {"desc": "", "lines": []})
            h["desc"] = h["desc"] or m.group(3).split("  ")[0].rstrip(":")
            groups, last, cont = [], None, False
            continue
        m = ITEM.match(s)
        if m:
            code, cd, dashes, rest = m.groups()
            h4 = code.replace(".", "")[:4]
            if h4 != head:  # heading row missing or wrapped: start the heading from the item code
                head = h4
                out.setdefault(head, {"desc": "", "lines": []})
                groups = []
            parts = re.split(r"\s{2,}", rest.strip())
            lvl = len(dashes or "")
            groups = [g for g in groups if g[0] < lvl]
            if len(parts) >= 3 and len(parts[1]) <= 8:
                rates = (parts[2:] + [""] * 6)[:6]
                ln = {"code": code, "cd": cd or "", "desc": parts[0].rstrip(":"), "path": [g[1] for g in groups],
                      "unit": parts[1], **dict(zip(COLS, rates))}
                ln["duty"] = duty_number(ln["general"])
                out[head]["lines"].append(ln)
                last, cont = ln, True
            elif dashes:  # a grouping row; a code quoted in running text (no dashes, no rates) is ignored
                groups.append([lvl, parts[0].rstrip(":")])
                last, cont = groups[-1], True
            else:
                cont = False
            continue
        indent = len(line) - len(line.lstrip())
        if cont and 20 <= indent <= 60 and not s.startswith(("Date:", "Heading", "Subheading", "SCHEDULE")):
            piece = re.split(r"\s{2,}", s)[0]
            if isinstance(last, dict):
                last["desc"] = (last["desc"] + " " + piece).rstrip(":")
            elif last is not None:
                last[1] = (last[1] + " " + piece).rstrip(":")
            continue
        cont = False
    return {h: v for h, v in out.items() if v["lines"]}, (max(dates) if dates else "")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "za.pdf"
        req = urllib.request.Request(URL, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r:
            pdf.write_bytes(r.read())
        text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")
    heads, updated = parse(text)
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"updated {updated}: {len(heads)} headings, {lines} lines")
    if len(heads) < 1000 or lines < 6000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": INDEX, "file": URL, "updated": updated, "fetched": fetched,
           "note": "SACU common external tariff (Schedule 1 Part 1). General rate for goods without a preference; "
                   "EU/UK, EFTA, SADC, MERCOSUR and AfCFTA columns as published. VAT, excise, anti-dumping duties "
                   "and permits are not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

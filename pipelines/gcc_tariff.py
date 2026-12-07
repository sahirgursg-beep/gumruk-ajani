#!/usr/bin/env python3
"""GCC Integrated Customs Tariff (12-digit), as published by Dubai Customs for the UAE.

The six GCC states (Bahrain, Kuwait, Oman, Qatar, Saudi Arabia, United Arab Emirates) apply one common external
tariff; since 2025 it is coded at 12 digits. Dubai Customs publishes the full code list with English and Arabic
descriptions and the duty rate as an Excel workbook (HSCodeMaster). Writes data/gcc-tariff/headings.json:

  {"source", "file", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.10.0000", "desc": "Metal office desk, being furniture.", "desc_ar": "...",
       "unit": "Kilograms", "duty": "5", "old": "94031010"}]}}}

duty is the customs duty in % (on CIF value) for goods from outside the GCC; text such as "Prohibited" is kept.
VAT (5% in the UAE, 15% in Saudi Arabia), excise and national restrictions are not included. Member states can
keep national exceptions; this file is the UAE's published version.
"""
import io
import json
import os
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

PAGE = "https://www.dubaicustoms.gov.ae/en/CustomsInformation/Pages/IntegratedCustomsTariff.aspx"
BASE = "https://www.dubaicustoms.gov.ae"
OUT = Path(os.environ.get("GCC_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "gcc-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def workbook_url(html):
    links = re.findall(r'href="([^"]*HSCodeMaster[^"]*\.xlsx)"', html, re.I)
    if not links:
        sys.exit("HSCodeMaster workbook link not found.")
    u = links[0]
    return u if u.startswith("http") else BASE + u


def _txt(v):
    return re.sub(r"\s+", " ", str(v if v is not None else "")).strip()


def rate(v):
    s = _txt(v)
    try:
        return f"{float(s):g}"
    except ValueError:
        return s


def parse_rows(rows):
    header = [_txt(c) for c in rows[0]]
    col = {name: header.index(name) for name in header if name}
    out = {}
    for r in rows[1:]:
        code = re.sub(r"\D", "", _txt(r[col["NewHSCode"]]))
        if len(code) != 12:
            continue
        h = code[:4]
        out.setdefault(h, {"desc": "", "lines": []})["lines"].append({
            "code": f"{code[:4]}.{code[4:6]}.{code[6:8]}.{code[8:]}",
            "desc": _txt(r[col["LongDescEn"]]), "desc_ar": _txt(r[col["LongDescAr"]]),
            "unit": _txt(r[col["StatisticalQtyUnit"]]), "duty": rate(r[col["DutyPercentage"]]),
            "old": _txt(r[col["OldHSCode"]])})
    for v in out.values():
        v["lines"].sort(key=lambda x: x["code"])
    return out


def main():
    import openpyxl
    url = workbook_url(get(PAGE).decode("utf-8", "replace"))
    wb = openpyxl.load_workbook(io.BytesIO(get(url)), read_only=True, data_only=True)
    rows = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
    heads = parse_rows(rows)
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"{url}: {len(heads)} headings, {lines} lines")
    if len(heads) < 1000 or lines < 10000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": PAGE, "file": url, "fetched": fetched,
           "note": "GCC common external tariff (12-digit), UAE publication by Dubai Customs. Duty in % for goods from "
                   "outside the GCC. VAT, excise, national exceptions and restrictions are not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

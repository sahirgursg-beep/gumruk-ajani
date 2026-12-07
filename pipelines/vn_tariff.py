#!/usr/bin/env python3
"""Vietnam import tariff (8-digit codes) with the preferential (MFN) import duty and VAT.

Source: the consolidated 2026 export-import tariff workbook compiled by a Vietnam Customs border-gate
branch (Chi cục Hải quan cửa khẩu Cảng Hòn Gai), linked from the WTO and Integration Center of VCCI
(trungtamwto.vn). Its rates come from Decree 26/2023/ND-CP on the preferential import tariff and its
amendments, Decree 174/2025 on VAT and the FTA decrees. The compiler notes it is a reference aid and
does not replace the legal texts. Sheet "BT2026" holds one row per code with Vietnamese and English
descriptions. Writes data/vn-tariff/headings.json:

  {"source", "file", "fetched", "headings": {"9403": {"desc", "desc_vi", "lines": [
      {"code": "9403.10.00", "desc", "desc_vi", "path", "unit", "duty", "normal", "vat", "cptpp", "evfta"}]}}}

duty is the preferential import duty ("thuế nhập khẩu ưu đãi"), which applies to WTO members such
as the U.S.; normal is the ordinary rate (150% of the preferential rate) for countries without MFN.
"""
import io
import json
import os
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

ARTICLE = "https://trungtamwto.vn/chuyen-de/31581-bieu-thue-xuat-nhap-khau-viet-nam-nam-2026"
FILE_ID = "1xw13gLDwE5Syf3QMxj3u86vrjsSfNraJ"
OUT = Path(os.environ.get("VN_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "vn-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"


def cell(v):
    s = "" if v is None else str(v)
    return "" if s == "nan" else re.sub(r"\s+", " ", s).strip()


def norm(h):
    return re.sub(r"\s+", " ", cell(h)).lower()


def find_columns(rows):
    for i, r in enumerate(rows[:30]):
        hs = [norm(c) for c in r]
        if "mã hàng" in hs:
            col = {}
            for j, h in enumerate(hs):
                if h == "mã hàng":
                    col["code"] = j
                elif "tiếng việt" in h and "desc_vi" not in col:
                    col["desc_vi"] = j
                elif "tiếng anh" in h and "desc" not in col:
                    col["desc"] = j
                elif h.startswith("đơn vị") and "unit" not in col:
                    col["unit"] = j
                elif h in ("nk ưu đãi",) and "duty" not in col:
                    col["duty"] = j
                elif h in ("nk tt",) and "normal" not in col:
                    col["normal"] = j
                elif h == "vat" and "vat" not in col:
                    col["vat"] = j
                elif h == "cptpp" and "cptpp" not in col:
                    col["cptpp"] = j
                elif h in ("evfta", "ev") and "evfta" not in col:
                    col["evfta"] = j
            return i, col
    return None, {}


def depth(t):
    m = re.match(r"^[\s\-–]*", t)
    return m.group(0).count("-") + m.group(0).count("–")


def clean(t):
    return re.sub(r"^[\s\-–]*", "", t).strip().rstrip(":").strip()


def rate(v):
    s = cell(v)
    try:
        f = float(s)
        return f"{f * 100:g}" if 0 < f < 1 and "." in s and len(s) > 3 else f"{f:g}"
    except ValueError:
        return s


def parse(rows):
    start, col = find_columns(rows)
    if start is None or "code" not in col:
        return {}
    out, head, stack = {}, None, []
    for r in rows[start + 1:]:
        r = list(r) + [None] * 120
        code = cell(r[col["code"]])
        d = re.sub(r"\D", "", code)
        en = cell(r[col.get("desc", col["code"])]) if "desc" in col else ""
        vi = cell(r[col.get("desc_vi", col["code"])]) if "desc_vi" in col else ""
        if len(d) == 4 and "." in code or len(d) == 4 and code.isdigit():
            head = d
            out.setdefault(head, {"desc": clean(en), "desc_vi": clean(vi), "lines": []})
            stack = []
            continue
        if head is None:
            continue
        lvl = depth(en or vi)
        if len(d) == 8:
            h = d[:4]
            if h != head:
                head = h
                out.setdefault(head, {"desc": "", "desc_vi": "", "lines": []})
                stack = []
            stack = [s for s in stack if s[0] < lvl]
            line = {"code": f"{d[:4]}.{d[4:6]}.{d[6:]}", "desc": clean(en), "desc_vi": clean(vi),
                    "path": [s[1] for s in stack], "unit": cell(r[col["unit"]]) if "unit" in col else ""}
            for k in ("duty", "normal", "vat", "cptpp", "evfta"):
                if k in col:
                    line[k] = rate(r[col[k]])
            out[head]["lines"].append(line)
        elif not d and (en or vi) and lvl > 0:
            stack = [s for s in stack if s[0] < lvl] + [(lvl, clean(en or vi))]
    return {h: v for h, v in out.items() if v["lines"]}


def main():
    import pandas as pd
    url = f"https://docs.google.com/spreadsheets/d/{FILE_ID}/export?format=xlsx"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=600) as r:
        blob = r.read()
    if blob[:2] != b"PK":
        sys.exit("download is not an xlsx file")
    df = pd.read_excel(io.BytesIO(blob), sheet_name="BT2026", header=None, dtype=str)
    heads = parse(df.values.tolist())
    lines = sum(len(v["lines"]) for v in heads.values())
    with_duty = sum(1 for v in heads.values() for ln in v["lines"] if ln.get("duty"))
    print(f"{len(heads)} headings, {lines} lines, {with_duty} with duty; columns: {find_columns(df.values.tolist())[1]}")
    for h in ("9403", "6109", "8703"):
        for ln in heads.get(h, {}).get("lines", [])[:2]:
            print("sample", ln)
    if len(heads) < 1000 or lines < 9000 or with_duty < 0.9 * lines:
        sys.exit("Sanity check failed; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": ARTICLE, "file": url, "fetched": fetched,
           "note": "Compiled by a Vietnam Customs branch from Decree 26/2023/ND-CP and amendments; reference aid, "
                   "the legal texts govern. Anti-dumping and special consumption tax not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

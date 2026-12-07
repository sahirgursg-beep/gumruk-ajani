#!/usr/bin/env python3
"""Korea: HSK tariff lines with the basic, WTO and Korea-US FTA rates, by heading.

Code list: Korea Customs Service, 관세청_HS부호 (data.go.kr dataset 15049722, KOGL Type 1: attribution),
committed as data/kr-tariff/hsk_codes.csv because the portal's download sits behind a browser session.
Rates: the Korea Customs Service FTA portal, one page per 10-digit code
(customs.go.kr/ftaportalkor/ad/ftaCnvn/AllTariffRate.do?hsNo=...), latest year per rate type.
Writes data/kr-tariff/headings.json:

  {"source", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.0000", "desc": "Metal furniture of a kind used in offices", "desc_ko": "...",
       "basic": "8", "wto": "0", "korus": "0", "duty": "0", "year": "2025"}]}}}

basic is the 기본세율, wto the WTO concession rate (C) and duty the lower of the two, which applies to
goods from WTO members. korus is the Korea-US FTA rate (FUS1). Adjustment and quota rates, other FTA rates
and VAT (10%) are not included.
"""
import csv
import html as H
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("KR_TARIFF_DIR", ROOT / "data" / "kr-tariff"))
CODES = ROOT / "data" / "kr-tariff" / "hsk_codes.csv"
RATE_URL = "https://www.customs.go.kr/ftaportalkor/ad/ftaCnvn/AllTariffRate.do?hsNo={}"
SOURCE = "https://www.data.go.kr/data/15049722/fileData.do"
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
KEEP = {"A": "basic", "C": "wto", "FUS1": "korus"}


def parse_rates(text):
    """Rate page -> {"basic": "8", "wto": "0", "korus": "0", "year": "2025"} using each type's latest row."""
    best = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", text, re.S):
        c = [re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", x))).strip()
             for x in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(c) < 4 or c[0] not in KEEP:
            continue
        start = c[3]
        if c[0] not in best or start > best[c[0]][1]:
            best[c[0]] = (c[2], start)
    out = {KEEP[k]: v[0] for k, v in best.items()}
    if best:
        out["year"] = max(v[1] for v in best.values())[:4]
    return out


def _num(v):
    try:
        return float(str(v).rstrip("%"))
    except (TypeError, ValueError):
        return None


def applied(r):
    b, w = _num(r.get("basic")), _num(r.get("wto"))
    vals = [x for x in (b, w) if x is not None]
    return f"{min(vals):g}" if vals else (r.get("basic") or "")


def fetch(code):
    for attempt in range(4):
        try:
            req = urllib.request.Request(RATE_URL.format(code), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return code, parse_rates(r.read().decode("utf-8", "replace"))
        except Exception:
            time.sleep(2 + attempt * 5)
    return code, None


def load_codes(path=CODES):
    with open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if re.fullmatch(r"\d{7,10}", r["code"])]
    # the portal file drops trailing zeros on some codes (01029090 is 0102909000)
    for r in rows:
        r["code"] = r["code"].ljust(10, "0")
    return rows


def build(codes, rates):
    out = {}
    for r in codes:
        c = r["code"]
        rt = rates.get(c) or {}
        line = {"code": f"{c[:4]}.{c[4:6]}.{c[6:]}", "desc": r["desc"], "desc_ko": r["desc_ko"],
                "basic": rt.get("basic", ""), "wto": rt.get("wto", ""), "korus": rt.get("korus", ""),
                "duty": applied(rt), "year": rt.get("year", "")}
        out.setdefault(c[:4], {"desc": "", "lines": []})["lines"].append(line)
    return out


def main():
    codes = load_codes()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    prev = {ln["code"].replace(".", ""): ln for v in old.get("headings", {}).values() for ln in v["lines"]}
    rates, failed = {}, 0
    with ThreadPoolExecutor(int(os.environ.get("KR_WORKERS", "6"))) as ex:
        for code, r in ex.map(fetch, [c["code"] for c in codes]):
            if r:
                rates[code] = r
            else:
                failed += 1
                p = prev.get(code)
                if p:
                    rates[code] = {k: p.get(k, "") for k in ("basic", "wto", "korus", "year")}
    heads = build(codes, rates)
    rated = sum(1 for v in heads.values() for ln in v["lines"] if ln["duty"])
    print(f"{len(codes)} codes, {len(heads)} headings, {rated} with a rate, {failed} fetch failures")
    if len(heads) < 1000 or rated < 0.9 * len(codes):
        sys.exit("Too little data; not writing.")
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": SOURCE, "rates": "https://www.customs.go.kr/ftaportalkor/", "fetched": fetched,
           "note": "Korea Customs Service HS code list (KOGL Type 1) and published tariff rates. duty is the lower "
                   "of the basic and WTO rates. Adjustment and quota tariffs and VAT (10%) are not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

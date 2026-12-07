#!/usr/bin/env python3
"""Ukraine: import duty rates from the State Customs Service open data (data.gov.ua, dataset "duty-rates").

The CSV has one row per 10-digit UKT ZED code: preferential import duty (the rate for goods from countries that
receive most-favoured-nation treatment, i.e. WTO members), full import duty (all other countries), the legal act,
and any export duty. It carries no descriptions. Since the Customs Tariff of Ukraine Law 2697-IX (2022) UKT ZED
follows the EU Combined Nomenclature, so descriptions are taken from the EU tariff data in this repository for the
same code (10, then 8, then 6 digits), and each line records which level matched.

Writes data/ua-tariff/headings.json:

  {"source", "file", "updated", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.20.20.00", "desc": "...", "desc_from": "EU 10" | "EU 8" | "EU 6" | "",
       "mfn": "0 %", "full": "5 %", "export": "", "act": "...", "duty": "0"}]}}}
"""
import csv
import io
import json
import os
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "https://data.gov.ua/api/3/action/package_show?id=duty-rates"
PAGE = "https://data.gov.ua/dataset/duty-rates"
OUT = Path(os.environ.get("UA_TARIFF_DIR", ROOT / "data" / "ua-tariff"))
EU = ROOT / "data" / "eu-tariff" / "headings.json"
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"


def get(url, timeout=300):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def pct(text):
    m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*%\s*", text or "")
    if not m:
        return ""
    v = m.group(1).replace(",", ".")
    return v.rstrip("0").rstrip(".") if "." in v else v


UNITS = {"л": "l", "кг": "kg", "шт": "piece", "т": "t", "пар": "pair", "м": "m", "м2": "m²", "м3": "m³",
         "1000 шт": "1000 pieces", "г": "g", "кар": "carat", "л 100% спирту": "l of pure alcohol"}


def english(rate):
    """'0,05 EUR за л' -> '0.05 EUR per l' (numbers and units only; the rate itself is unchanged)."""
    rate = re.sub(r"(\d),(\d)", r"\1.\2", (rate or "").strip())
    m = re.match(r"^(.*?)\s+за\s+(.+)$", rate)
    if m:
        unit = m.group(2).strip()
        rate = f"{m.group(1)} per {UNITS.get(unit, unit)}"
    return rate


def eu_names(doc):
    """({10-digit code: desc}, {4-digit heading: desc})."""
    lines, heads = {}, {}
    for h, v in (doc or {}).get("headings", {}).items():
        heads[h] = v.get("desc", "")
        for ln in v.get("lines", []):
            d = re.sub(r"\D", "", ln.get("code", ""))
            if d and ln.get("desc"):
                lines.setdefault(d.ljust(10, "0")[:10], ln["desc"])
    return lines, heads


def prefixes(names):
    """{8 or 6 digit prefix: description of the first EU line under it}."""
    out = {}
    for c in sorted(names):
        for n in (8, 6):
            out.setdefault(c[:n], names[c])
    return out


def describe(code, names, pre):
    if code in names:
        return names[code], "EU 10"
    for n, label in ((8, "EU 8"), (6, "EU 6")):
        if code[:n] in pre:
            return pre[code[:n]], label
    return "", ""


def build(rows, names, heads):
    out, pre = {}, prefixes(names)
    for r in rows:
        code = re.sub(r"\D", "", r.get("uktzedCode", ""))
        if len(code) != 10:
            continue
        mfn, full = english(r.get("importDutyPreferentialRate")), english(r.get("importDutyFullRate"))
        desc, src = describe(code, names, pre)
        ln = {"code": f"{code[:4]}.{code[4:6]}.{code[6:8]}.{code[8:]}", "desc": desc, "desc_from": src,
              "mfn": mfn, "full": full}
        if (r.get("exportDutyRate") or "").strip():
            ln["export"] = english(r["exportDutyRate"])
        if (r.get("importDutyLegalActId") or "").strip():
            ln["act"] = r["importDutyLegalActId"].strip()
        ln["duty"] = pct(mfn)
        h = out.setdefault(code[:4], {"desc": heads.get(code[:4], ""), "lines": []})
        h["lines"].append(ln)
    return {k: v for k, v in sorted(out.items())}


def main():
    pkg = json.loads(get(PACKAGE, 120))["result"]
    res = next((r for r in pkg["resources"] if r.get("url", "").lower().endswith(".csv")), None)
    if not res:
        sys.exit("No CSV resource in the duty-rates dataset.")
    text = get(res["url"]).decode("utf-8-sig", "replace")
    rows = list(csv.DictReader(io.StringIO(text)))
    names, heads = eu_names(json.loads(EU.read_text(encoding="utf-8")) if EU.exists() else {})
    doc_heads = build(rows, names, heads)
    lines = sum(len(v["lines"]) for v in doc_heads.values())
    named = sum(1 for v in doc_heads.values() for ln in v["lines"] if ln["desc"])
    updated = (res.get("last_modified") or res.get("created") or pkg.get("metadata_modified") or "")[:10]
    print(f"{len(rows)} rows; {len(doc_heads)} headings, {lines} lines, {named} with a description; updated {updated}")
    if len(doc_heads) < 1150 or lines < 9000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == doc_heads else date.today().isoformat()
    doc = {"source": PAGE, "file": res["url"], "updated": updated, "fetched": fetched,
           "note": "State Customs Service of Ukraine open data. 'mfn' is the preferential import duty that applies "
                   "to goods from WTO members and other countries with most-favoured-nation treatment; 'full' applies "
                   "to the rest. FTA rates (EU DCFTA and others), VAT (20%) and excise are not included. Descriptions "
                   "come from the EU Combined Nomenclature for the same code (UKT ZED follows it).",
           "headings": doc_heads}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

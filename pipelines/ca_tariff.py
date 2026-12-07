#!/usr/bin/env python3
"""Canadian Customs Tariff (CBSA) by heading: 10-digit classification numbers with MFN and key
preferential rates.

Source: CBSA "Customs Tariff" Excel file (one row per heading, subheading, 8-digit tariff item and
10-digit statistical suffix). Rates sit on the 8-digit tariff item and apply to its 10-digit lines.
Writes data/ca-tariff/headings.json:

  {"source", "file", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.30.00.00", "desc", "path", "unit", "mfn", "ust", "mxt", "ceut", "ukt", "cptpt", "gt"}]}}}

UST = United States Tariff (CUSMA), MXT = Mexico, CEUT = EU (CETA), UKT = United Kingdom,
CPTPT = CPTPP, GT = General Tariff (countries without MFN treatment).
Parsing works on plain row dicts so it is testable without Excel libraries.
"""
import io
import json
import os
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

# The CBSA publishes a new file name with each amendment (T2026, T2026-1, ...). Newest first.
CANDIDATES = [
    "https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/{y}/01-99/01-99-{y}-{n}-eng.xlsx",
    "https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/{y}/01-99/01-99-{y}-eng.xlsx",
]
SOURCE = "https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/"
OUT = Path(os.environ.get("CA_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "ca-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
RATES = ("MFN", "UST", "MXT", "CEUT", "UKT", "CPTPT", "GT")


def cell(v):
    s = "" if v is None else str(v)
    return "" if s == "nan" else re.sub(r"\s+", " ", s).strip()


def parse(rows):
    """rows: dicts with TARIFF, DESC1..3, UOM and rate columns -> {heading: {...}}."""
    nodes = {}      # digits -> description, for every row (later rows win)
    items = {}      # 8-digit tariff item -> rates
    stats = []      # (digits, code, unit)
    for r in rows:
        code = cell(r.get("TARIFF"))
        digits = re.sub(r"\D", "", code)
        if len(digits) < 4:
            continue
        desc = " ".join(x for x in (cell(r.get(k)) for k in ("DESC1", "DESC2", "DESC3")) if x)
        nodes[digits] = desc.rstrip(":").rstrip(".")
        if len(digits) == 8:
            items[digits] = {k.lower(): cell(r.get(k)) for k in RATES if cell(r.get(k))}
        elif len(digits) == 10:
            stats.append((digits, code, cell(r.get("UOM"))))
    out = {}
    seen = set()
    for digits, code, unit in stats:
        if digits in seen:
            continue
        seen.add(digits)
        h = digits[:4]
        head = out.setdefault(h, {"desc": nodes.get(h, ""), "lines": []})
        path = [nodes[p] for p in (digits[:5], digits[:6], digits[:8])
                if p in nodes and nodes[p] and p != digits]
        # drop a parent that only repeats the line's own words ("Asses" over "Asses")
        own = nodes.get(digits, "")
        path = [p for i, p in enumerate(path) if p != own and (i == 0 or p != path[i - 1])]
        line = {"code": code, "desc": own, "path": path, "unit": unit or None}
        line.update(items.get(digits[:8], {}))
        head["lines"].append(line)
    for v in out.values():
        v["lines"].sort(key=lambda x: x["code"])
    return out


def fetch():
    y = date.today().year
    tried = []
    for year in (y, y - 1):
        for n in range(9, 0, -1):
            url = CANDIDATES[0].format(y=year, n=n)
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                    return url, r.read()
            except Exception as ex:  # noqa: BLE001 - try the next amendment number
                tried.append(f"{url}: {ex}")
            time.sleep(0.3)
        url = CANDIDATES[1].format(y=year)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return url, r.read()
        except Exception as ex:  # noqa: BLE001
            tried.append(f"{url}: {ex}")
    sys.exit("No CBSA tariff file found:\n" + "\n".join(tried[-4:]))


def main():
    import pandas as pd
    url, blob = fetch()
    df = pd.read_excel(io.BytesIO(blob), sheet_name=0, dtype=str)
    heads = parse(df.to_dict("records"))
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"{url}: {len(heads)} headings, {lines} lines")
    if len(heads) < 1000 or lines < 8000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": SOURCE, "file": url, "fetched": fetched,
           "note": "Rates in Canadian dollars where specific. Surtaxes and Chapter 99 relief not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

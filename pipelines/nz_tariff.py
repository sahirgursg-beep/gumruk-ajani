#!/usr/bin/env python3
"""New Zealand: Working Tariff Document, from the CusMod tariff data files published by NZ Customs.

NZ Customs publishes tariff.tar.gz (refreshed every 24 hours) for customs software: Tariff_Details.csv (items and
statistical keys with descriptions and validity dates) and Tariff_Rates.csv (rates per rate group with formulas).
"~" separated, latin-1. Only rows valid today are kept; the normal tariff (rate group NML) is the duty.
Writes data/nz-tariff/headings.json:

  {"source", "stamp", "fetched", "headings": {"9403": {"desc": "", "lines": [
      {"code": "9403.10.02.00G", "desc": "Metal drafting stands", "unit": "", "duty": "Free" | "5%" | "<formula>"}]}}}

Formula 1 is Free and formula 3 is factor A percent of the value for duty; other formulas (specific or compound
duties) are kept as "formula N" with their factors. GST (15%) and excise-equivalent duties are not included.
"""
import io
import json
import os
import sys
import tarfile
import urllib.request
from datetime import date, datetime
from pathlib import Path

PAGE = "https://www.customs.govt.nz/business/tariffs/tariff-classifications-and-rates/"
URL = "https://www.customs.govt.nz/media/0nmaamqd/tariff.tar.gz"
OUT = Path(os.environ.get("NZ_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "nz-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"


def d(s):
    parts = s.split()
    return datetime.strptime(" ".join(parts[:3]), "%b %d %Y").date() if len(parts) >= 3 else None


def valid(start, end, today):
    a, b = d(start), d(end)
    return (a is None or a <= today) and (b is None or b >= today)


def rate_text(formula, a):
    if formula == "1":
        return "Free"
    if formula == "3" and a:
        v = float(a)
        return "Free" if v == 0 else f"{v:g}%"
    return f"formula {formula}" + (f" (A={float(a):g})" if a else "")


def parse(details, rates, today):
    """details/rates: lists of "~" split rows without the header."""
    duty = {}
    for r in rates:
        if len(r) < 11 or r[5] != "NML" or not valid(r[6], r[7], today):
            continue
        duty[tuple(r[:5])] = rate_text(r[9], r[10])
    out = {}
    for r in details:
        if len(r) < 15 or not valid(r[12], r[13], today):
            continue
        key = tuple(r[:5])
        code = f"{r[0]}{r[1]}.{r[2]}.{r[3]}.{r[4]}{r[5]}"
        out.setdefault(r[0] + r[1], {"desc": "", "lines": []})["lines"].append({
            "code": code, "desc": " ".join(r[14].split()), "unit": r[7], "duty": duty.get(key, "")})
    for v in out.values():
        v["lines"].sort(key=lambda x: x["code"])
    return out


def rows(blob):
    lines = blob.decode("latin-1").splitlines()
    return [ln.split("~") for ln in lines[1:] if ln.strip()]


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        tf = tarfile.open(fileobj=io.BytesIO(r.read()))
    files = {m.name.split("/")[-1]: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
    stamp = files.get("time_stamp.txt", b"").decode().strip()
    heads = parse(rows(files["Tariff_Details.csv"]), rows(files["Tariff_Rates.csv"]), date.today())
    lines = sum(len(v["lines"]) for v in heads.values())
    rated = sum(1 for v in heads.values() for ln in v["lines"] if ln["duty"])
    print(f"{stamp}: {len(heads)} headings, {lines} lines, {rated} with a normal rate")
    if len(heads) < 1000 or lines < 7000 or rated < 0.9 * lines:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": PAGE, "file": URL, "stamp": stamp, "fetched": fetched,
           "note": "Normal tariff (rate group NML) valid on the fetch date, from NZ Customs CusMod data files. "
                   "Preferential rates, GST and excise-equivalent duties are not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

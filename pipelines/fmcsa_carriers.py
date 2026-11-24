#!/usr/bin/env python3
"""FMCSA Company Census File -> static lookup shards for the DOT / MC number lookup.

Source: FMCSA Company Census File on data.transportation.gov (dataset az4n-8mr2), public Socrata API.
Scope: active entities that are authorized for hire or hold an MC/MX/FF docket (carriers, brokers, forwarders).
Personal contact data (phone, email, officer names) is never stored.

Writes (not committed; built into the site):
  <out>/dot/<n>.json   {dot: [legal, dba, city, state, power_units, drivers, operation, dockets, hazmat, rating, mcs150, for_hire]}
                       for DOT numbers n*1000 .. n*1000+999
  <out>/mc/<n>.json    {docket number: dot} for MC/MX/FF numbers n*1000 .. n*1000+999
  <out>/meta.json      counts and the date collected
Refuses (exit non-zero) if far fewer records come back than expected.
"""
import json, os, sys, time, urllib.parse, urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

API = "https://data.transportation.gov/resource/az4n-8mr2.json"
FIELDS = ["dot_number", "legal_name", "dba_name", "phy_city", "phy_state", "power_units", "total_drivers", "carrier_operation", "classdef",
          "docket1prefix", "docket1", "docket1_status_code", "docket2prefix", "docket2", "docket2_status_code", "docket3prefix", "docket3",
          "docket3_status_code", "hm_ind", "safety_rating", "mcs150_date"]
WHERE = "status_code='A' AND (classdef like '%AUTHORIZED FOR HIRE%' OR docket1 IS NOT NULL)"
PAGE = 50000
MIN_RECORDS = 400000
UA = "LoadAndDuty data pipeline (+https://loadandduty.com)"
OPS = {"A": "Interstate", "B": "Intrastate, hazmat", "C": "Intrastate, non-hazmat"}


def fetch(offset):
    q = urllib.parse.urlencode({"$select": ",".join(FIELDS), "$where": WHERE, "$order": "dot_number", "$limit": PAGE, "$offset": offset})
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": UA, "X-App-Token": os.environ.get("SOCRATA_APP_TOKEN", "")} if os.environ.get("SOCRATA_APP_TOKEN") else {"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except Exception as err:  # transient API errors: retry with backoff
            if attempt == 3:
                raise
            print(f"retry {offset}: {err}")
            time.sleep(10 * (attempt + 1))


def num(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return None


def record(r):
    dockets = []
    for i in (1, 2, 3):
        p, n, st = r.get(f"docket{i}prefix"), r.get(f"docket{i}"), r.get(f"docket{i}_status_code")
        if p and n:
            dockets.append([p, int(n), st or ""])
    mcs = r.get("mcs150_date") or ""
    return [r.get("legal_name") or "", r.get("dba_name") or "", (r.get("phy_city") or "").title(), r.get("phy_state") or "",
            num(r.get("power_units")), num(r.get("total_drivers")), OPS.get(r.get("carrier_operation"), ""), dockets,
            1 if r.get("hm_ind") == "Y" else 0, r.get("safety_rating") or "", f"{mcs[:4]}-{mcs[4:6]}-{mcs[6:8]}" if len(mcs) == 8 else "",
            1 if "AUTHORIZED FOR HIRE" in (r.get("classdef") or "") else 0]


def main(out):
    out = Path(out)
    by_dot, by_mc, n = defaultdict(dict), defaultdict(dict), 0
    offset = 0
    while True:
        rows = fetch(offset)
        for r in rows:
            dot = num(r.get("dot_number"))
            if not dot:
                continue
            rec = record(r)
            by_dot[dot // 1000][dot] = rec
            for p, d, _ in rec[7]:
                by_mc[d // 1000][f"{p}{d}"] = dot
            n += 1
        print(f"offset {offset}: {len(rows)} rows, {n} total")
        if len(rows) < PAGE:
            break
        offset += PAGE
        time.sleep(1)
    if n < MIN_RECORDS:
        sys.exit(f"Only {n} records; expected at least {MIN_RECORDS}. Not publishing.")
    for sub, data in (("dot", by_dot), ("mc", by_mc)):
        (out / sub).mkdir(parents=True, exist_ok=True)
        for k, v in data.items():
            (out / sub / f"{k}.json").write_text(json.dumps(v, separators=(",", ":"), ensure_ascii=False))
    meta = {"records": n, "collected": datetime.now(timezone.utc).date().isoformat(), "dockets": sum(len(v) for v in by_mc.values())}
    (out / "meta.json").write_text(json.dumps(meta))
    print(meta)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "carriers")

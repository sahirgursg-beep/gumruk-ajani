#!/usr/bin/env python3
"""Record what changed in a tariff file since the last committed version.

  python pipelines/tariff_changes.py tr      # compares data/tr-tariff/headings.json with git HEAD

Appends one entry per run with changes to data/<m>-tariff/changes.json:
  [{"date": "2026-12-07", "fetched_old": "...", "fetched_new": "...",
    "changes": [{"code": "...", "kind": "rate|added|removed|description", "old": ..., "new": ...}]}]
Keeps the last 200 runs. The app uses this to alert brokers about codes they have used.
An entry made right after the pipeline code itself changed is marked "method": true. Those differences come from
how we read the source, not from the tariff, and are left out of the public change pages.
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP = 200


def rate_of(market, ln):
    if market == "tr":
        return {"du": ln.get("du"), "igv": max([g.get("du") or 0 for g in ln.get("igv", [])] or [0])}
    if market == "vn":
        return {"duty": ln.get("duty"), "vat": ln.get("vat")}
    if market in ("br", "gcc", "nz", "no", "ch", "eac"):
        return {"duty": ln.get("duty"), "rate": ln.get("rate")} if market in ("no", "ch", "eac") else ln.get("duty")
    if market == "my":
        return {"rate": ln.get("rate"), "sst": ln.get("sst")}
    if market == "ua":
        return {"mfn": ln.get("mfn"), "full": ln.get("full")}
    if market == "lk":
        return {k: ln.get(k) for k in ("general", "vat", "pal", "cess", "sscl") if ln.get(k)}
    if market == "za":
        return {k: ln.get(k) for k in ("general", "eu_uk", "efta", "sadc", "mercosur", "afcfta") if ln.get(k)}
    if market == "kr":
        return {"duty": ln.get("duty"), "korus": ln.get("korus")}
    if market == "mx":
        return {"igi": ln.get("igi")}
    if market == "cn":
        return {"duty": ln.get("duty"), "general": ln.get("general")}
    if market == "jp":
        return {"duty": ln.get("duty"), "general": ln.get("general")}
    if market == "ca":
        return {k: ln.get(k) for k in ("mfn", "ust", "ceut", "ukt", "gt") if ln.get(k)}
    return ln.get("duty")


def flatten(market, doc):
    out = {}
    for v in (doc or {}).get("headings", {}).values():
        for ln in v.get("lines", []):
            out[ln["code"]] = (rate_of(market, ln), ln.get("desc", ""))
    return out


def diff(market, old, new):
    a, b = flatten(market, old), flatten(market, new)
    ch = []
    for code in sorted(set(a) | set(b)):
        if code not in a:
            ch.append({"code": code, "kind": "added", "new": b[code][0], "desc": b[code][1]})
        elif code not in b:
            ch.append({"code": code, "kind": "removed", "old": a[code][0], "desc": a[code][1]})
        else:
            if a[code][0] != b[code][0]:
                ch.append({"code": code, "kind": "rate", "old": a[code][0], "new": b[code][0], "desc": b[code][1]})
            elif a[code][1] != b[code][1]:
                ch.append({"code": code, "kind": "description", "old": a[code][1], "new": b[code][1]})
    return ch


def _last_commit(path):
    out = subprocess.run(["git", "log", "-1", "--format=%ct", "--", path], cwd=ROOT, capture_output=True).stdout.decode().strip()
    return int(out) if out else 0


def method_changed(market, rel):
    """True when the pipeline was edited after the data file was last committed."""
    return _last_commit(f"pipelines/{market}_tariff.py") > _last_commit(rel)


def main(market):
    rel = f"data/{market}-tariff/headings.json"
    path = ROOT / rel
    if not path.exists():
        return
    try:
        old = json.loads(subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True,
                                        check=True).stdout.decode("utf-8"))
    except subprocess.CalledProcessError:
        print("no previous version; nothing to compare")
        return
    new = json.loads(path.read_text(encoding="utf-8"))
    ch = diff(market, old, new)
    print(f"{market}: {len(ch)} changed lines")
    if not ch:
        return
    log_path = path.parent / "changes.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    log.append({"date": date.today().isoformat(), "fetched_old": old.get("fetched"),
                "fetched_new": new.get("fetched"), "method": method_changed(market, rel), "changes": ch})
    log_path.write_text(json.dumps(log[-KEEP:], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])

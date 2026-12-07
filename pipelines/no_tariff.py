#!/usr/bin/env python3
"""Norway: customs tariff (Tolltariffen) from Norwegian Customs open data (data.toll.no, CKAN).

Two data sets, located through the CKAN API so a new resource id does not break the pipeline:
  customstariffstructure - the English tariff tree (sections, chapters, headings, commodity numbers)
  tollavgiftssats        - current and future customs duty rates per commodity number and country group
Most industrial goods are duty-free in Norway; commodity numbers missing from tollavgiftssats carry no duty.
The rate for country group TALL (all countries without a preference) valid today is the duty.
Writes data/no-tariff/headings.json:

  {"source", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.00", "desc": "...", "path": [...], "rate": "Free" | "10%" | "NOK 5.44/kg", "duty": "0" | "10" | ""}]}}}

VAT (25%), other import fees and restrictions are not included.
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

API = "https://data.toll.no/api/3/action/package_show?id={}"
OUT = Path(os.environ.get("NO_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "no-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def json_resource(pkg):
    res = json.loads(get(API.format(pkg)))["result"]["resources"]
    url = next(r["url"] for r in res if (r.get("format") or "").upper() == "JSON" and "description" not in r["url"])
    return json.loads(get(url))


def _clean(s):
    return " ".join(str(s or "").split()).strip().rstrip(":").strip()


def walk(tree):
    """English tariff tree -> {heading: {"desc", "lines": [{code, desc, path}]}}."""
    out = {}

    def rec(node, head, path):
        for d in node.get("divisions", []) + node.get("headings", []):  # sub-chapters keep headings apart
            t = d.get("type")
            if t == "heading":
                h = d["id"]
                out.setdefault(h, {"desc": _clean(d.get("description")), "lines": []})
                rec(d, h, [])
            elif t == "commodity" and head:
                i = d["id"]
                out[head]["lines"].append({"code": f"{i[:4]}.{i[4:6]}.{i[6:8]}", "desc": _clean(d.get("item")),
                                           "path": list(path)})
            else:  # sub-headings, and groupings above heading level (sub-chapters)
                rec(d, head, path + [_clean(d.get("description"))] if head else [])

    for sec in tree.get("sections", []):
        for ch in sec.get("chapters", []):
            rec(ch, None, [])
    return {h: v for h, v in out.items() if v["lines"]}


def current(sats, today):
    iso = today.isoformat()
    ok = [s for s in sats if (s.get("fomdato") or "") <= iso and (not s.get("tomdato") or s["tomdato"] >= iso)]
    return max(ok, key=lambda s: s.get("fomdato") or "") if ok else None


def rate_of(s):
    v = (s.get("satsVerdi") or "").replace(",", ".")
    try:
        f = float(v)
    except ValueError:
        return v, ""
    if f >= 999999:
        return "", ""
    unit = (s.get("satsEnhet") or "").strip()
    if unit == "P":
        return ("Free" if f == 0 else f"{f:g}%"), f"{f:g}"
    if f == 0:
        return "Free", "0"
    per = {"K": "/kg"}.get(unit, " per " + (s.get("satsEnhetBeskrivelse") or unit).lower())
    return f"NOK {f:g}{per}", ""


def apply_rates(heads, rates, today):
    by_id = {}
    for v in rates.get("varer", []):
        for a in v.get("avtalesatser", []):
            if a.get("landgruppe") == "TALL":
                s = current(a.get("sats", []), today)
                if s:
                    by_id[v["id"]] = rate_of(s)
    n = 0
    for v in heads.values():
        for ln in v["lines"]:
            r = by_id.get(ln["code"].replace(".", ""))
            ln["rate"], ln["duty"] = r if r and r[0] else ("Free", "0")
            n += bool(r and r[0])
    return n


def main():
    heads = walk(json_resource("customstariffstructure"))
    n = apply_rates(heads, json_resource("tollavgiftssats"), date.today())
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"{len(heads)} headings, {lines} lines, {n} with a customs duty rate")
    if len(heads) < 1000 or lines < 6000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": "https://data.toll.no/", "fetched": fetched,
           "note": "Norwegian Customs open data: tariff structure and the customs duty for all countries (TALL) valid "
                   "on the fetch date; lines without a duty rate are duty-free. VAT and other fees are not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

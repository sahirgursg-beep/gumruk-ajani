#!/usr/bin/env python3
"""UK Global Tariff by heading, from the UK Trade Tariff API (HMRC / Department for Business and Trade).

For every 4-digit heading, keeps the declarable 10-digit commodity codes with their description,
the third-country (MFN) duty and the VAT rate(s). Writes data/uk-tariff/headings.json:

  {"source", "licence", "fetched", "headings": {"9503": {"desc", "lines": [
      {"code": "9503001000", "desc": "...", "duty": "0.00 %", "vat": ["20.00 %"]}, ...]}}}

Contains public sector information licensed under the Open Government Licence v3.0.
The API needs no key. We fetch politely: one request at a time with a short pause.
"""
import json
import os
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

# TARIFF_SERVICE=xi reads the Northern Ireland service, which applies the EU Common Customs Tariff:
# its third-country duty (measure type 103) is the EU's erga omnes rate. That run writes data/eu-tariff
# and leaves VAT out (the XI VAT shown is UK VAT, not an EU rate).
XI = os.environ.get("TARIFF_SERVICE") == "xi"
API = "https://www.trade-tariff.service.gov.uk/" + ("xi/api/v2" if XI else "api/v2")
SOURCE = "https://www.trade-tariff.service.gov.uk/" + ("xi/" if XI else "")
LICENCE = "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"
OUT = Path(os.environ.get("UK_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / ("eu-tariff" if XI else "uk-tariff")))
UA = "LoadAndDuty data pipeline (https://loadandduty.com/)"
PAUSE = 0.25

DUTY_TYPES = ("103", "105")  # third country duty, then non-preferential duty under authorised use
VAT_TYPES = () if XI else ("305",)


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as ex:  # noqa: BLE001 - retried, then raised
            if i == tries - 1:
                raise
            print(f"retry {url}: {ex}", file=sys.stderr)
            time.sleep(2 * (i + 1))


def headings_in_chapter(doc):
    """4-digit heading codes listed in a chapter response."""
    out = []
    for item in doc.get("included", []):
        if item["type"] == "heading":
            code = item["attributes"].get("goods_nomenclature_item_id", "")[:4]
            if code.isdigit() and code not in out:
                out.append(code)
    return out


def parse_heading(doc):
    """Heading description and its declarable commodity lines with duty and VAT."""
    inc = doc.get("included", [])
    expr = {i["id"]: i["attributes"].get("base", "") for i in inc if i["type"] == "duty_expression"}
    meas = {}
    for i in inc:
        if i["type"] != "measure":
            continue
        rel = i.get("relationships", {})
        mt = ((rel.get("measure_type") or {}).get("data") or {}).get("id")
        de = ((rel.get("duty_expression") or {}).get("data") or {}).get("id")
        meas[i["id"]] = (mt, expr.get(de, "").strip())
    by_sid = {i["attributes"].get("goods_nomenclature_sid"): i["attributes"] for i in inc if i["type"] == "commodity"}

    def label(a):
        """A leaf's own words, led by its parent's when they are too short to stand alone ("Other")."""
        own = (a.get("description_plain") or a.get("description") or "").strip()
        parent = by_sid.get(a.get("parent_sid"))
        if parent and len(own) < 30:
            p = (parent.get("description_plain") or parent.get("description") or "").strip().rstrip(":")
            if p:
                return f"{p[:80]} – {own}"
        return own

    lines, seen = [], set()
    for i in inc:
        if i["type"] != "commodity":
            continue
        a = i["attributes"]
        if not (a.get("leaf") and a.get("declarable", True)):
            continue
        code = a.get("goods_nomenclature_item_id", "")
        if len(code) != 10 or code in seen:
            continue
        seen.add(code)
        got = [meas[m["id"]] for m in ((i.get("relationships", {}).get("overview_measures") or {}).get("data") or []) if m["id"] in meas]
        duty = next((v for t in DUTY_TYPES for mt, v in got if mt == t and v), "")
        vat = sorted({v for mt, v in got if mt in VAT_TYPES and v}, key=lambda s: float(s.split()[0]) if s.split()[0].replace(".", "", 1).isdigit() else 99)
        lines.append({"code": code, "desc": label(a),
                      "duty": duty, "vat": vat})
    lines.sort(key=lambda x: x["code"])
    attrs = doc.get("data", {}).get("attributes", {})
    return {"desc": (attrs.get("description_plain") or attrs.get("description") or "").strip(), "lines": lines}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chapters = [f"{n:02d}" for n in range(1, 98) if n != 77]
    result = {}
    for ch in chapters:
        try:
            heads = headings_in_chapter(get(f"{API}/chapters/{ch}"))
        except Exception as ex:  # noqa: BLE001 - a reserved chapter can 404
            print(f"chapter {ch}: {ex}", file=sys.stderr)
            continue
        time.sleep(PAUSE)
        for h in heads:
            try:
                result[h] = parse_heading(get(f"{API}/headings/{h}"))
            except Exception as ex:  # noqa: BLE001 - logged, the rest goes on
                print(f"heading {h}: {ex}", file=sys.stderr)
            time.sleep(PAUSE)
        print(f"chapter {ch}: {len(heads)} headings")
    lines = sum(len(v["lines"]) for v in result.values())
    if len(result) < 1000 or lines < 8000:
        sys.exit(f"Too little data ({len(result)} headings, {lines} lines); not writing.")
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == result else date.today().isoformat()
    doc = {"source": SOURCE, "licence": LICENCE, "fetched": fetched, "headings": result}
    if XI:
        doc["note"] = ("EU Common Customs Tariff third-country (erga omnes) duty, read from the UK Trade "
                       "Tariff Northern Ireland (XI) service. Preferences, anti-dumping and VAT not included.")
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(result)} headings, {lines} commodity lines")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Switzerland (and Liechtenstein): Tares working tariff, Federal Office for Customs and Border Security (FOCBS/BAZG).

FOCBS publishes the tariff as Excel files on its "free data delivery" page: the tariff structure with texts in four
languages (Tarifstruktur.xlsx) and the duty rates in four chapter ranges (duty_rates_chapter_XX_to_YY.xlsx), one row
per tariff number, relief code, rate type and country group, each with its validity dates.

Swiss duties are specific: francs per 100 kg gross (or per piece, per litre ...), not a percentage of value.
Since 1 January 2024 Switzerland charges no duty on industrial goods (chapters 25-97 except some agricultural
products), so most normal rates there are CHF 0.

Writes data/ch-tariff/headings.json:

  {"source", "file", "updated", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.1000", "desc": "...", "path": [...], "rate": "Free" | "CHF 12.50 per 100 kg gross",
       "eu": "Free" | ..., "duty": "0" | ""}]}}}

Only rows with relief code 00 (no conditions), valid today, are used. duty is "0" when the normal rate is nil,
otherwise empty (a specific duty has no percentage).
"""
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

PAGE = "https://www.bazg.admin.ch/en/tares-free-data-delivery-on-customers-request"
OUT = Path(os.environ.get("CH_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "ch-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
LINK = re.compile(r"https://www\.bazg\.admin\.ch/dam/en/sd-web/[\w-]+/(?:duty_rates_chapter_\d+_to_\d+|Tarifstruktur)\.xlsx")
NORMAL, EU = "100000", "100001"


def get(url, timeout=600, tries=5):
    import http.client
    import time
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except (http.client.IncompleteRead, ConnectionError, TimeoutError, urllib.error.URLError) as ex:
            if i == tries - 1:
                raise
            print(f"retry {url}: {ex!r}")
            time.sleep(10 * (i + 1))


def as_date(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    try:
        return datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
    except ValueError:
        try:
            return datetime.strptime(str(v)[:10], "%d.%m.%Y").date()
        except ValueError:
            return None


def rate_text(value, unit):
    try:
        v = float(value)
    except (TypeError, ValueError):
        return ""
    if v == 0:
        return "Free"
    unit = re.sub(r"\s+", " ", str(unit or "")).strip()
    return f"CHF {v:,.2f} {unit}".strip()


def read_rates(rows, today):
    """{tariff number: {"rate": ..., "eu": ...}} from the duty-rate sheet rows (header row first)."""
    rows = iter(rows)
    head = None
    for r in rows:
        if r and "TN8 Nr" in r:
            head = {name: i for i, name in enumerate(r) if name}
            break
    if head is None:
        raise ValueError("duty-rate header not found")
    ix = {k: head[k] for k in ("TN8 Nr", "ZCO Code", "LDG Nr", "ANS berechnet", "ANS Vdat berechnet",
                               "ANS Bdat berechnet")}
    unit_col = head.get("BGL Txt E Faktor")
    out = {}
    for r in rows:
        code = r[ix["TN8 Nr"]]
        if not code or str(r[ix["ZCO Code"]]).zfill(2) != "00":
            continue
        grp = str(r[ix["LDG Nr"]] or "")
        if grp not in (NORMAL, EU):
            continue
        frm, to = as_date(r[ix["ANS Vdat berechnet"]]), as_date(r[ix["ANS Bdat berechnet"]])
        if (frm and frm > today) or (to and to < today):
            continue
        text = rate_text(r[ix["ANS berechnet"]], r[unit_col] if unit_col is not None else "")
        key = "rate" if grp == NORMAL else "eu"
        out.setdefault(str(code), {}).setdefault(key, text)  # first valid row wins (seasonal rows follow)
    return out


def read_structure(rows):
    """[(type, number, indent, english text)] in tariff order."""
    rows = iter(rows)
    head = None
    for r in rows:
        if r and "Typ" in r:
            head = {name: i for i, name in enumerate(r) if name}
            break
    if head is None:
        raise ValueError("structure header not found")
    t, n, ind, txt = head["Typ"], head["Numm"], head["Einrueck"], head.get("Text E", head.get("Text D"))
    out = []
    for r in rows:
        if not r or not r[t]:
            continue
        text = re.sub(r"\s+", " ", str(r[txt] or "")).strip()
        out.append((str(r[t]).strip(), str(r[n] or "").strip(), int(r[ind] or 0), text))
    return out


def build(structure, rates):
    heads, path = {}, []
    h4 = None
    for typ, num, ind, text in structure:
        if typ == "TN4":
            h4, path = num.replace(".", ""), []
            heads[h4] = {"desc": text[:1].upper() + text[1:], "lines": []}
        elif typ in ("VT6", "VT8", "TN6"):
            path = [p for p in path if p[0] < ind] + [(ind, text)]
        elif typ == "TN8":
            if not h4 or not num.replace(".", "").startswith(h4):  # a heading without subdivisions has no TN4 row
                h4, path = num.replace(".", "")[:4], []
                heads.setdefault(h4, {"desc": text[:1].upper() + text[1:], "lines": []})
            r = rates.get(num)
            if not r or "rate" not in r:
                continue
            ln = {"code": num, "desc": text, "path": [p[1] for p in path if p[0] < ind], "rate": r["rate"]}
            if r.get("eu") and r["eu"] != r["rate"]:
                ln["eu"] = r["eu"]
            ln["duty"] = "0" if r["rate"] == "Free" else ""
            heads[h4]["lines"].append(ln)
    return {k: v for k, v in sorted(heads.items()) if v["lines"]}


def main():
    import openpyxl
    html = get(PAGE, 120).decode("utf-8", "replace")
    links = sorted(set(LINK.findall(html)))
    rate_files = [u for u in links if "duty_rates_chapter" in u]
    struct = next((u for u in links if u.endswith("Tarifstruktur.xlsx")), None)
    if len(rate_files) < 4 or not struct:
        sys.exit(f"Expected 4 duty-rate files and the structure file, found {links}")
    today = date.today()
    rates, sheets = {}, []
    for u in rate_files:
        wb = openpyxl.load_workbook(io.BytesIO(get(u)), read_only=True)
        got = 0
        for ws in wb.worksheets:  # a file may be split over several sheets
            try:
                part = read_rates(ws.iter_rows(values_only=True), today)
            except ValueError:
                continue
            sheets.append(ws.title)
            got += len(part)
            rates.update(part)
        print(f"{u.rsplit('/', 1)[-1]}: sheets {wb.sheetnames}, {got} numbers")
    wb = openpyxl.load_workbook(io.BytesIO(get(struct)), read_only=True)
    structure = read_structure(wb.worksheets[0].iter_rows(values_only=True))
    known = {n for typ, n, _, _ in structure if typ == "TN8"}
    print(f"structure {wb.sheetnames}: {len(known)} numbers; rated but not in structure: {len(set(rates) - known)}")
    heads = build(structure, rates)
    tn4 = [n for typ, n, _, _ in structure if typ == "TN4"]
    gone = [n for n in tn4 if n.replace(".", "") not in heads]
    print(f"structure headings {len(tn4)}, without rated lines {len(gone)}: {gone[:60]}")
    lines = sum(len(v["lines"]) for v in heads.values())
    stamps = [as_date(s) for s in sheets if as_date(s)]
    updated = max(stamps).isoformat() if stamps else ""
    print(f"{len(rates)} rated numbers; {len(heads)} headings, {lines} lines; sheets {sheets}")
    if len(heads) < 1150 or lines < 7000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else today.isoformat()
    doc = {"source": PAGE, "file": rate_files, "updated": updated, "fetched": fetched,
           "note": "Swiss working tariff (Tares), normal rate without conditions, valid today. Swiss duties are "
                   "specific (francs per 100 kg gross, per piece ...); industrial goods have been duty-free since "
                   "1 January 2024. EU preferential rate shown where it differs. VAT (8.1%) and other levies are "
                   "not included.",
           "headings": heads}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

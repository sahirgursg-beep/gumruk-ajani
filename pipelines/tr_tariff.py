#!/usr/bin/env python3
"""Turkish import tariff (GTİP, 12 digits) with customs duty and additional customs duty (İGV).

Sources (T.C. Ticaret Bakanlığı, official downloads):
  * 2026 Türk Gümrük Tarife Cetveli (TGTC, Karar 10781): positions, descriptions, unit, base rate.
  * İthalat Rejimi Kararı (Karar 3350) consolidated annex lists I-IV: applied duty by country group.
  * İthalat Rejimi Kararına Ek Karar (İGV, Karar 3351) Ek-1/2/3: additional customs duty.

For every 4-digit heading we keep each 12-digit line with:
  desc / path   own description and its parent descriptions inside the heading
  unit, base   TGTC unit and base rate (474 sayılı vergi haddi column)
  du           duty for "Diğer Ülkeler" (non-preferential origin, e.g. United States, China)
  eu           duty for column 1 / AB-BK (EU, UK, EFTA and FTA partners)
  emy          additional financial charge for DÜ where the list has one (lists III, IV)
  igv          [{"annex": "EK-1", "du": 25.0}, ...] additional customs duty for DÜ
  list         which İthalat Rejimi list the rate came from

Not included yet: list V (suspensions by kayıt no), lists VI/VII (end-use), anti-dumping, KDV/ÖTV.
Parsing works on plain row lists so it can be tested without Excel libraries; reading the
.xls/.xlsx files needs pandas, xlrd and openpyxl (installed in the workflow).
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

FILES = {
    "tgtc": "https://ticaret.gov.tr/data/5dee4b8813b876e93804be6f/2026 TGTC.zip",
    "rejim": "https://ticaret.gov.tr/data/68d2951f13b876c2509a480b/rejim 2026 (27-08-2026).zip",
    "igv": "https://ticaret.gov.tr/data/63bd486013b8763b44f9da6c/İGV.zip",
}
SOURCE = "https://ticaret.gov.tr/gumruk-islemleri/mevzuat"
OUT = Path(os.environ.get("TR_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "tr-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
DU_TOKENS = {"DÜ", "D.Ü.", "D.Ü", "7"}
LISTS = ("I", "II", "III", "IV")


# ---------- helpers ----------

def cell(v):
    s = "" if v is None else str(v)
    return "" if s == "nan" else s.replace("\n", " ").strip()


def code12(v):
    """12-digit GTİP from '0101.21.00.00.00' or '10121000000' (leading zero lost in Excel)."""
    d = re.sub(r"\D", "", cell(v))
    return d.zfill(12) if 10 <= len(d) <= 12 else None


def rate(v):
    """Rate as a number; '10(3)' -> 10.0 (footnote kept by rate_notes); other text kept as is ('T2')."""
    s = cell(v).replace(",", ".")
    if s == "":
        return None
    m = re.match(r"^(\d+(?:\.\d+)?)\s*((?:\(\s*\d+\s*\)\s*)*)$", s)
    if m:
        return round(float(m.group(1)), 2)
    return s  # e.g. "T2" (tarım payı table reference)


def rate_notes(v):
    """Footnote numbers attached to a rate cell: '0(1) (2)' -> ['1', '2']."""
    return re.findall(r"\((\d+)\)", cell(v))


def depth(text):
    """Nesting level from the leading '- - -' run of a TGTC description."""
    m = re.match(r"^[\s\-–]*", text)
    return m.group(0).count("-") + m.group(0).count("–") if m else 0


def clean_desc(text):
    return re.sub(r"\s+", " ", re.sub(r"^[\s\-–]*", "", text)).strip().rstrip(":").strip()


# ---------- TGTC (descriptions) ----------

def parse_tgtc(rows):
    """Rows of one chapter sheet -> {heading: {"desc", "lines": [...]}}.

    Columns: position no, description, unit, base rate. Group rows without a code ('- Atlar:')
    give context to the lines below them.
    """
    out, head, stack, last = {}, None, [], None
    for r in rows:
        r = list(r) + [None] * 4
        raw_code, text, unit, base = cell(r[0]), cell(r[1]), cell(r[2]), cell(r[3])
        digits = re.sub(r"\D", "", raw_code)
        if len(digits) == 4 and "." in raw_code:  # heading '01.01'
            head = digits
            out[head] = {"desc": clean_desc(text), "lines": []}
            stack, last = [], None
            continue
        if head is None and not code12(raw_code):
            continue
        if not raw_code and not text:
            continue
        lvl = depth(text)
        desc = clean_desc(text)
        if not desc:
            continue
        if not raw_code and lvl == 0:
            # wrapped description: belongs to the previous row
            if last is not None:
                last["desc"] = (last["desc"] + " " + desc).strip()
            elif stack:
                stack[-1] = (stack[-1][0], stack[-1][1] + " " + desc)
            continue
        stack = [s for s in stack if s[0] < lvl]
        c = code12(raw_code)
        if c and c[:4] != head:
            # heading without subdivisions: the line itself opens it ('0501.00.00.00.00')
            head = c[:4]
            out.setdefault(head, {"desc": desc, "lines": []})
            stack = []
        if c:
            line = {"code": c, "desc": desc, "path": [s[1] for s in stack], "unit": unit or None, "base": rate(base)}
            out[head]["lines"].append(line)
            last = line
        else:
            last = None
        stack.append((lvl, desc))
    return {h: v for h, v in out.items() if v["lines"]}  # drop deleted (mülga) headings


# ---------- İthalat Rejimi / İGV lists (rates) ----------

def header_columns(rows):
    """Find (first data row, DÜ columns, EU column) from the header rows of a list sheet."""
    first = None
    for i, r in enumerate(rows):
        if code12(r[0] if r else None):
            first = i
            break
    if first is None:
        return None, [], None
    du, eu = [], None
    width = max(len(r) for r in rows[:first + 1])
    for j in range(2, width):
        tokens = [cell(r[j]) for r in rows[:first] if j < len(r)]
        tokens = [t for t in tokens if t]
        if any(t in DU_TOKENS for t in tokens):
            du.append(j)
        if eu is None and any(t == "1" or re.search(r"\bAB\b", t) for t in tokens):
            eu = j
    return first, du, eu


def parse_rates(rows, label):
    """Rows of one list sheet -> {code: {"du", "eu", "emy", "list"}}."""
    first, du, eu = header_columns(rows)
    out = {}
    if first is None or not du:
        return out
    for r in rows[first:]:
        r = list(r)
        c = code12(r[0] if r else None)
        if not c:
            continue
        get = lambda j: rate(r[j]) if j is not None and j < len(r) else None  # noqa: E731
        rec = {"du": get(du[0]), "eu": get(eu), "list": label}
        notes = sorted(set(rate_notes(r[du[0]]) + (rate_notes(r[eu]) if eu is not None and eu < len(r) else [])))
        if notes:
            rec["notes"] = notes
        if len(du) > 1:
            rec["emy"] = get(du[1])
        if rec["du"] is None:
            continue
        out.setdefault(c, rec)
    return out


def list_label(filename):
    """Roman numeral of an İthalat Rejimi list file, e.g. 'II Sayılı Liste (27-40).xlsx' -> 'II'."""
    base = filename.rsplit("/", 1)[-1]
    m = re.match(r"^\s*(VII|VI|IV|V|III|II|I)\s+say", base, re.I)
    return m.group(1).upper() if m else None


def igv_annex(filename, sheet):
    """'EK-1' / 'EK-2' / 'EK-3' for the final İGV sheets; None for working sheets."""
    if "çalışma" in sheet.lower() or "calisma" in sheet.lower():
        return None
    for text in (sheet, filename):
        m = re.search(r"ek\s*-?\s*(\d)", text, re.I)
        if m:
            return f"EK-{m.group(1)}"
    return None


# ---------- merge ----------

def add_new_splits(tgtc, rates):
    """Codes split after the TGTC Excel was published (e.g. Karar 11507, 11.07.2026) exist in the
    İthalat Rejimi lists but not in TGTC. Add each under its heading with the description of the
    TGTC line it was split from (longest shared prefix, at least 8 digits) and mark it; the old,
    now unrated parent line is replaced. Returns the number of codes added."""
    by_code = {ln["code"]: (h, ln) for h, v in tgtc.items() for ln in v["lines"]}
    added, replaced = 0, set()
    for c in sorted(set(rates) - set(by_code)):
        best = None
        for n in range(11, 7, -1):
            cands = [k for k in by_code if k[:n] == c[:n] and k not in rates]
            if cands:
                best = min(cands)
                break
        if not best:
            continue
        h, parent = by_code[best]
        if h != c[:4]:
            continue
        ln = {"code": c, "desc": parent["desc"], "path": parent["path"], "unit": parent["unit"],
              "base": parent["base"], "split_from": best}
        tgtc[h]["lines"].append(ln)
        replaced.add(best)
        added += 1
    for h in tgtc:
        tgtc[h]["lines"] = sorted((ln for ln in tgtc[h]["lines"] if ln["code"] not in replaced),
                                  key=lambda ln: ln["code"])
    return added


def merge(tgtc, rates, igv):
    lines = covered = 0
    for h in tgtc.values():
        for ln in h["lines"]:
            lines += 1
            r = rates.get(ln["code"])
            if r:
                covered += 1
                ln.update({k: v for k, v in r.items() if v is not None})
            g = igv.get(ln["code"])
            if g:
                ln["igv"] = g
    return lines, covered


# ---------- I/O ----------

def fetch(url, tries=6):
    req = urllib.request.Request(urllib.parse.quote(url, safe=":/()"), headers={"User-Agent": UA})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except Exception as ex:  # noqa: BLE001 - retried, then raised
            if i == tries - 1:
                raise
            print(f"retry {url}: {ex}", file=sys.stderr)
            time.sleep(15 * (i + 1))


def sheets(data):
    import pandas as pd  # only needed when reading real files
    for name, df in pd.read_excel(io.BytesIO(data), sheet_name=None, header=None, dtype=str).items():
        yield name, df.values.tolist()


def excel_members(blob):
    z = zipfile.ZipFile(io.BytesIO(blob))
    for info in z.infolist():
        if info.filename.lower().endswith((".xls", ".xlsx")):
            yield info.filename, z.read(info)


def main():
    blobs = {k: fetch(u) for k, u in FILES.items()}

    tgtc = {}
    for name, data in excel_members(blobs["tgtc"]):
        if "notlar" in name.lower():  # chapter notes, not positions
            continue
        for _, rows in sheets(data):
            for h, v in parse_tgtc(rows).items():
                tgtc.setdefault(h, v)

    rates = {}
    for name, data in excel_members(blobs["rejim"]):
        label = list_label(name)
        if label not in LISTS:
            continue
        for _, rows in sheets(data):
            for c, rec in parse_rates(rows, label).items():
                rates.setdefault(c, rec)

    igv = {}
    for name, data in excel_members(blobs["igv"]):
        for sheet, rows in sheets(data):
            annex = igv_annex(name, sheet)
            if not annex:
                continue
            for c, rec in parse_rates(rows, annex).items():
                igv.setdefault(c, []).append({"annex": annex, "du": rec["du"]})

    # headings with no rated line at all are legacy positions (e.g. 8469, 8520) or chapter 99
    # (non-commercial goods); the İthalat Rejimi lists give them no duty, so leave them out.
    dropped = sorted(h for h, v in tgtc.items() if not any(ln["code"] in rates for ln in v["lines"]))
    for h in dropped:
        del tgtc[h]
    print(f"dropped headings without any rate: {' '.join(dropped)}")
    print(f"new splits added from İthalat Rejimi: {add_new_splits(tgtc, rates)}")
    lines, covered = merge(tgtc, rates, igv)
    tg_codes = {ln["code"] for v in tgtc.values() for ln in v["lines"]}
    no_rate = sorted(tg_codes - set(rates))
    rate_only = sorted(set(rates) - tg_codes)
    print(f"TGTC lines without a rate ({len(no_rate)}): {' '.join(no_rate[:60])}")
    print(f"rate codes not in TGTC ({len(rate_only)}): {' '.join(rate_only[:60])}")
    with_igv = sum(1 for h in tgtc.values() for ln in h["lines"] if "igv" in ln)
    print(f"headings={len(tgtc)} lines={lines} with_duty={covered} with_igv={with_igv} rate_codes={len(rates)}")
    if len(tgtc) < 1000 or lines < 12000:
        sys.exit("Sanity check failed: too few headings or lines")
    if covered < 0.85 * lines:
        sys.exit(f"Sanity check failed: only {covered}/{lines} lines matched a duty rate")

    doc = {
        "source": SOURCE,
        "files": FILES,
        "decisions": {"tgtc": "Karar 10781 (2026 TGTC)", "rejim": "Karar 3350 (İthalat Rejimi Kararı)",
                      "igv": "Karar 3351 (İlave Gümrük Vergisi)"},
        "not_included": ["V sayılı liste (askıya alma)", "VI/VII sayılı liste (nihai kullanım)",
                         "anti-damping", "KDV", "ÖTV"],
        "igv_consolidated_through": "Karar 11508 (Resmî Gazete 11.07.2026, 33307)",
        "lines_without_rate": no_rate,
        "rate_codes_not_in_tgtc": rate_only,
        "fetched": date.today().isoformat(),
        "headings": dict(sorted(tgtc.items())),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        if old.get("headings") == doc["headings"] and old.get("files") == doc["files"]:
            doc["fetched"] = old.get("fetched", doc["fetched"])
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

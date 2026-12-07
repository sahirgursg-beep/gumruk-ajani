#!/usr/bin/env python3
"""Sri Lanka: National Imports Tariff Guide (NITG), Sri Lanka Customs.

Sri Lanka Customs publishes the NITG as one PDF per chapter, bundled in a ZIP linked from the import tariff page and
re-issued with each gazette change. Each page is a wide table whose columns are found from the page's own header
(pdftotext -layout keeps every value at the left edge of its column):

  HS Code | Description | Unit | ICL/SLSI | AP AD BN GT IN PK SA SF SD SG (preferential) | Gen Duty | VAT |
  PAL Gen/SG | Cess Gen/SG | Surcharge on customs duty | SSCL | SCL   (+ Excise (S.P.D) / Luxury tax in some chapters)

Writes data/lk-tariff/headings.json:

  {"source", "file", "updated", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.30.10", "desc": "...", "path": [...], "unit": "u", "general": "20%", "vat": "18%",
       "pal": "10%", "cess": "15%", "sscl": "2.5%", "pref": {"IN": "Free", ...}, "duty": "20"}]}}}

duty is the general rate as a number when ad valorem ("0" for Free), else empty. "Ex" means exempt.
Where a cell spans several printed lines (e.g. "20% or Rs.150/= per kg") the pieces are joined.
"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

INDEX = "https://www.customs.gov.lk/duty-changes/import-tariff/"
OUT = Path(os.environ.get("LK_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "lk-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
PREF = ("AP", "AD", "BN", "GT", "IN", "PK", "SA", "SF", "SD", "SG")

CODE = re.compile(r"^\s*(?:(\d{2}\.\d{2})\s+)?(\d{4}\.\d{2}(?:\.\d{2})?)(?=\s|$)")
HEAD = re.compile(r"^\s{0,20}(\d{2})\.(\d{2})\s{2,}(\S.*)$")
FOOT = re.compile(r"Section\s+[IVXL]+\s*-\s*Chapter|Sri Lanka Customs National Imports Tariff Guide")
HDR_WORDS = {"Customs", "Duty", "L", "C", "S", "on", "Surcharge", "Gen", "GEN", "SG", "threshhold", "exceeding",
             "Value", "Rate", "the", "amount", "Luxury", "Tax", "Threshold", "Free", "of", "it", "(S.P.D)", "Excise"}
WORD = re.compile(r"\S+")
UPDATED = re.compile(r"Updated[\s_-]*(\d{2})\.(\d{2})\.(\d{4})", re.I)


def words(line):
    return [(m.start(), m.group()) for m in WORD.finditer(line)]


GOOD_RATE = re.compile(r"Free|Ex|\d+(?:\.\d+)?%|(?:\d+(?:\.\d+)?% or )?R[Ss]\.? ?[\d,.]+ ?(?:/=|/-)? ?per \S+(?: \S+)?")
RATE = re.compile(r"^(?:\d+(?:\.\d+)?%|Free|Ex|EX)$")


def phrases(line, start=0):
    """One cell's text: words one space apart, e.g. "20% or" or "Rs.100/= per kg" (a lone rate starts a new cell,
    since neighbouring columns can be a single space apart)."""
    out = []
    for m in WORD.finditer(line):
        x, w = m.start(), m.group()
        if x < start:
            continue
        if out and x - out[-1][2] == 1 and not RATE.match(w):
            out[-1] = (out[-1][0], out[-1][1] + " " + w, m.end())
        else:
            out.append((x, w, m.end()))
    return [(x, w) for x, w, _ in out]


def columns(block):
    """Column start positions from the header lines of one page."""
    ws = [w for ln in block for w in words(ln)]
    ap_line = next(ln for ln in block if re.search(r"\bAP\s+AD\s+BN\b", ln))
    apw = words(ap_line)
    cols, i = [], 0
    for name in PREF:  # preferential columns, left to right
        while i < len(apw) and apw[i][1] != name:
            i += 1
        if i < len(apw):
            cols.append((apw[i][0], "pref:" + name))
            i += 1
    sg = cols[-1][0] if cols else 0
    vat = next((x for x, w in ws if w == "VAT"), None)
    if vat is None:
        return None
    gen = [x for x, w in ws if w in ("Gen", "Duty") and sg < x < vat]
    if gen:
        cols.append((min(gen), "general"))
    cols.append((vat, "vat"))
    rest = sorted({(x, w) for x, w in ws if x > vat and w in ("Gen", "GEN", "SG")})
    for (x, w), name in zip(rest, ("pal", "pal_sg", "cess", "cess_sg")):
        cols.append((x, name))
    for label, name in (("Surcharge", "surcharge"), ("SSCL", "sscl"), ("Excise", "excise"), ("Luxury", "luxury")):
        x = next((x for x, w in ws if w == label), None)
        if x is not None:
            cols.append((x, name))
    right = [x for x, w in ws if w in ("C", "L") and x > vat]
    if right:
        cols.append((max(right), "scl"))
    unit = next((x for x, w in ws if w in ("Unit", "Un")), None)
    icl = next((x for x, w in ws if w.startswith("ICL")), None)
    desc = next((x for x, w in ws if w == "Description"), 40)
    return {"cols": sorted(cols), "unit": unit or (icl - 8 if icl else 85), "icl": icl or (unit or 85) + 8, "desc": desc}


def place(cols, x):
    """The column whose start is nearest to x (values are printed at, or a little off, their column's left edge)."""
    if not cols or x < cols[0][0] - 6:
        return None
    return min(cols, key=lambda c: (abs(c[0] - x), -c[0]))[1]


def page_offset(rows, vat):
    """Some pages print the values a few characters left or right of the header; measure it on the VAT column."""
    seen = {}
    for ln in rows:
        if CODE.match(ln) or HEAD.match(ln):
            for x, w in words(ln):
                if w == "18%" and abs(x - vat) <= 12:
                    seen[x - vat] = seen.get(x - vat, 0) + 1
    return max(seen, key=seen.get) if seen else 0


def duty_number(g):
    g = g.strip().lower()
    if g == "free":
        return "0"
    m = re.fullmatch(r"(\d+(?:\.\d+)?)%", g)
    return m.group(1) if m else ""


def parse(text):
    out, head, groups = {}, None, []
    lines, last, pending = [], None, {}
    pages = text.split("\f")
    for page in pages:
        rows = page.split("\n")
        hdr = next((k for k, ln in enumerate(rows) if re.search(r"\bAP\s+AD\s+BN\b", ln)), None)
        if hdr is None:
            continue
        end = hdr + 1
        while end < min(len(rows), hdr + 6) and not CODE.match(rows[end]) and not HEAD.match(rows[end]):
            end += 1
        lay = columns(rows[max(0, hdr - 6):end])
        if not lay:
            continue
        off = page_offset(rows[end:], dict((n, x) for x, n in lay["cols"]).get("vat", 0))
        cols = [(x + off, n) for x, n in lay["cols"]]
        unit_x, icl_x = lay["unit"], lay["icl"]
        first_col = cols[0][0] if cols else icl_x + 4
        in_hdr = True
        for ln in rows[hdr + 1:]:
            if not ln.strip() or FOOT.search(ln):
                continue
            m = CODE.match(ln)
            if m and m.start(2) > lay["desc"] - 4:  # a code quoted inside a description, not a tariff line
                m = None
            if in_hdr and not m and all(w in HDR_WORDS for _, w in words(ln)):
                continue
            in_hdr = False
            hm = HEAD.match(ln) if not m else None
            ws = words(ln)
            if hm:
                head = hm.group(1) + hm.group(2)
                h = out.setdefault(head, {"desc": "", "lines": []})
                h["desc"] = h["desc"] or " ".join(w for x, w in ws[1:] if x < unit_x - 1)
                groups, last = [], ("head", head)
                data = phrases(ln, unit_x - 1)
                if data and any(place(cols, x) in ("general", "vat") for x, _ in data):
                    rec = {"code": head + ".00", "level": 0, "desc": "", "cells": {}, "unit": ""}
                    fill(rec, data, cols, unit_x, icl_x)
                    lines.append(rec)
                    last = ("hline", rec, head)
                continue
            if m and ("SLSI" in ln or (lines and lines[-1]["code"] == m.group(2))):
                last = ("skip",)  # the row repeated at the top of a page (or inside its header)
                continue
            if m:
                code = m.group(2)
                if m.group(1):
                    head = m.group(1).replace(".", "")
                    out.setdefault(head, {"desc": "", "lines": []})
                    if code[:4] != head:  # misprint in the guide (e.g. 85.34 3534.00): the heading wins
                        code = head + code[4:]
                start = m.end()
                body = [(x, w) for x, w in ws if x >= start]
                dash = body[0][1] if body and re.fullmatch(r"-+", body[0][1]) else ""
                if dash:
                    body = body[1:]
                rec = {"code": code, "level": len(dash), "desc": " ".join(w for x, w in body if x < unit_x - 1),
                       "cells": {}, "unit": ""}
                fill(rec, phrases(ln, unit_x - 1), cols, unit_x, icl_x)
                if pending:
                    for k, v in pending.items():
                        rec["cells"][k] = v + " " + rec["cells"].get(k, "")
                    pending = {}
                lines.append(rec)
                last = ("line", rec)
                continue
            if last is None or last[0] == "skip":
                continue
            desc = [w for x, w in ws if x < unit_x - 1]
            data = phrases(ln, unit_x - 1)
            if last[0] == "head" and desc and re.fullmatch(r"-+", desc[0]) and not data:
                grp = {"code": None, "level": len(desc[0]), "desc": " ".join(desc[1:]), "cells": {}, "unit": ""}
                lines.append(grp)
                last = ("line", grp)
                continue
            if last[0] == "head":
                if desc:
                    out[last[1]]["desc"] += " " + " ".join(desc)
                if data and any(place(cols, x) in ("general", "vat") for x, _ in data):
                    # a heading without subdivisions: its rates are printed on the heading row itself
                    rec = {"code": last[1][:2] + last[1][2:] + ".00", "level": 0, "desc": "", "cells": {}, "unit": ""}
                    fill(rec, data, cols, unit_x, icl_x)
                    lines.append(rec)
                    last = ("hline", rec, last[1])
                continue
            if last[0] == "hline":  # description of a heading-level line continues in the heading text
                if desc:
                    out[last[2]]["desc"] += " " + " ".join(desc)
                if not data:
                    continue
                last = ("line", last[1])
                desc = []
            if desc and re.fullmatch(r"-+", desc[0]) and not data:
                grp = {"code": None, "level": len(desc[0]), "desc": " ".join(desc[1:]), "cells": {}, "unit": ""}
                lines.append(grp)
                last = ("line", grp)
                continue
            rec = last[1]
            if desc:
                rec["desc"] += " " + " ".join(desc)
            if data:
                has_rates = bool(rec["cells"].get("general") or rec["cells"].get("vat"))
                if not has_rates and any(place(cols, x) in ("general", "vat") for x, _ in data):
                    fill(rec, data, cols, unit_x, icl_x)
                else:  # a piece of a multi-line cell: "... or" belongs to the next row, the rest to this one
                    frag = {}
                    for x, w in data:
                        if x >= first_col - 1:
                            k = place(cols, x)
                            if k:
                                frag[k] = (frag.get(k, "") + " " + w).strip()
                    for k, v in frag.items():
                        if v.endswith(" or") or v == "or":
                            pending[k] = (pending.get(k, "") + " " + v).strip()
                        else:
                            rec["cells"][k] = (rec["cells"].get(k, "") + " " + v).strip()
    # build headings: a row with rates is a tariff line; a row without rates that is followed by a deeper row is a
    # group (its text becomes the path of the lines beneath it)
    stack, cur = [], ""
    for idx, r in enumerate(lines):
        nxt = lines[idx + 1] if idx + 1 < len(lines) else None
        rated = bool(r["cells"].get("general") or r["cells"].get("vat"))
        if r["code"] and r["code"][:4] != cur:
            stack, cur = [], r["code"][:4]
        stack = [g for g in stack if g[0] < r["level"]]
        desc = clean(r["desc"])
        if not r["code"] or (nxt is not None and nxt["code"] is not None and nxt["level"] > r["level"]
                             and nxt["code"].startswith(r["code"][:7])) or (not rated and nxt is not None and nxt["level"] > r["level"]):
            stack.append((r["level"], desc))
            continue
        if not rated:
            continue
        h4 = r["code"].replace(".", "")[:4]
        h = out.setdefault(h4, {"desc": "", "lines": []})
        c = {k: clean(v) for k, v in r["cells"].items()}
        for k in ("vat", "pal", "sscl", "surcharge", "pal_sg", "cess_sg") + tuple("pref:" + p for p in PREF):
            if k in c:  # single-value columns: keep the rate, drop pieces of a neighbouring multi-line cell
                m = re.search(r"\d+(?:\.\d+)?%|\bFree\b|\bEx\b|\bEX\b", c[k])
                c[k] = m.group(0).replace("EX", "Ex") if m else ""
        ln = {"code": r["code"], "desc": desc or clean(out[h4]["desc"]).rstrip("."), "path": [g[1] for g in stack if g[1]], "unit": r["unit"],
              "general": c.get("general", ""), "vat": c.get("vat", ""), "pal": c.get("pal", ""),
              "cess": c.get("cess", ""), "surcharge": c.get("surcharge", ""), "sscl": c.get("sscl", ""),
              "scl": c.get("scl", ""), "excise": c.get("excise", ""),
              "pref": {k[5:]: v for k, v in c.items() if k.startswith("pref:") and v}}
        ln = {k: v for k, v in ln.items() if v not in ("", {}) or k in ("code", "desc", "general", "path")}
        if ln["general"] and not GOOD_RATE.fullmatch(ln["general"]):
            ln["general"], ln["check"] = "", True  # the printed cell is broken across lines; see the guide
        ln["duty"] = duty_number(ln["general"])
        h["lines"].append(ln)
    for h in out.values():
        h["desc"] = clean(h["desc"]).rstrip(".")
    return {k: v for k, v in sorted(out.items()) if v["lines"]}


def fill(rec, data, cols, unit_x, icl_x):
    for x, w in data:
        if x < icl_x - 1:
            rec["unit"] = (rec["unit"] + " " + w).strip()
            continue
        if x < cols[0][0] - 3:  # ICL/SLSI licence marks
            continue
        k = place(cols, x)
        if k:
            rec["cells"][k] = (rec["cells"].get(k, "") + " " + w).strip()


def clean(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"/\s+=", "/=", s)
    return re.sub(r"\s*:$", "", s)


def zip_url():
    req = urllib.request.Request(INDEX, headers={"User-Agent": UA})
    html = urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")
    links = [u for u in re.findall(r'href="([^"]+\.zip)"', html, re.I) if "tariff" in u.lower()]
    if not links:
        sys.exit("No tariff ZIP linked from the import tariff page.")
    return links[0]


def main():
    url = zip_url()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req, timeout=900).read()))
    texts = []
    with tempfile.TemporaryDirectory() as tmp:
        for n in sorted(z.namelist()):
            if not re.search(r"Chap[_ .]*\d+N?\.pdf$", n, re.I):
                continue
            pdf = Path(tmp) / "c.pdf"
            pdf.write_bytes(z.read(n))
            texts.append(subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True,
                                        check=True).stdout.decode("utf-8", "replace"))
    heads = parse("\f".join(texts))
    lines = sum(len(v["lines"]) for v in heads.values())
    m = UPDATED.search(url)
    updated = f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else ""
    print(f"{url}: {len(texts)} chapters, {len(heads)} headings, {lines} lines")
    if len(heads) < 1150 or lines < 5000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": INDEX, "file": url, "updated": updated, "fetched": fetched,
           "note": "Sri Lanka Customs National Imports Tariff Guide. General customs duty plus VAT, PAL, EDB Cess, "
                   "surcharge, SSCL and Special Commodity Levy as printed; preferential rates under APTA, GSTP, "
                   "ISFTA (IN), PSFTA (PK), SAPTA, SAFTA and SLSFTA (SG). 'Ex' means exempt. A guide; the gazette governs.",
           "headings": heads}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

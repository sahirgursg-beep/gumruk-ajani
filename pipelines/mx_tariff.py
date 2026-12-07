#!/usr/bin/env python3
"""Mexico: Ley de los Impuestos Generales de Importación y de Exportación (LIGIE), tariff by heading.

Source: the consolidated text published by the Cámara de Diputados (Leyes Federales vigentes), as a Word
file. The text carries every reform up to the date printed in its header (last checked: DOF 29-12-2025).
The .doc is converted to HTML with LibreOffice and the tariff table is read row by row.
Writes data/mx-tariff/headings.json:

  {"source", "reform", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.03", "desc": "Muebles de metal ...", "path": [...], "unit": "Pza",
       "igi": "35", "duty": "35", "exp": "Ex."}]}}}

igi is the general import duty (IGI, % ad valorem) as printed; "Ex." means exempt. duty is the same rate
as a number ("0" for exempt). It applies to origins without a trade agreement with Mexico; goods that
qualify under USMCA/T-MEC or other agreements pay the preferential rate instead. IVA (16%), DTA and
quotas are not included.
"""
import html as H
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

DOC = "https://www.diputados.gob.mx/LeyesBiblio/doc/LIGIE_2022.doc"
PAGE = "https://www.diputados.gob.mx/LeyesBiblio/ref/ligie_2022.htm"
OUT = Path(os.environ.get("MX_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "mx-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"

HEADING = re.compile(r"^(\d{2})\.(\d{2})$")
SUB = re.compile(r"^(\d{4})\.(\d{2})$")
FRAC = re.compile(r"^(\d{4})\.(\d{2})\.(\d{2})$")
NOTE = re.compile(
    r"\s*(?:(?:Fracción|Fracciones|Arancel|Descripción|Unidad|Partida|Subpartida|Texto|Párrafo|Nota)\b[^.]{0,60}?"
    r"\b(?:reformad|modificad|adicionad|derogad|corregid)\w*|(?:Reformad|Adicionad|Derogad)\w*\s+DOF)\b.*$",
    re.S)
REFORM = re.compile(r"[ÚU]ltima\s+Reforma\s+(?:publicada\s+)?DOF\s+(\d{2}-\d{2}-\d{4})", re.I)


def clean(t):
    return NOTE.sub("", t).strip().rstrip(":.").strip()


def cells(row):
    return [re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]


def number(rate):
    r = rate.strip().rstrip(".")
    if r.lower() in ("ex", "exento"):
        return "0"
    return r if re.fullmatch(r"\d+(?:\.\d+)?", r) else ""


def parse_rows(rows):
    out, head, groups = {}, None, []
    for c in rows:
        if len(c) < 3:
            continue
        code, dash, desc = c[0], c[1], c[2]
        m = HEADING.match(code)
        if m:
            head = m.group(1) + m.group(2)
            out.setdefault(head, {"desc": clean(desc), "lines": []})
            groups = []
            continue
        if head is None:
            continue
        lvl = len(dash) if set(dash) == {"-"} else 0
        m = SUB.match(code)
        if (m or (not code and lvl)) and not FRAC.match(code):
            if m and m.group(1) != head:
                continue
            groups = [g for g in groups if g[0] < lvl] + [[lvl, clean(desc)]]
            continue
        m = FRAC.match(code)
        if not m or m.group(1) != head:
            continue
        if re.match(r"^\(?Derogad", desc, re.I):
            continue
        unit = c[3] if len(c) > 3 else ""
        igi = c[4] if len(c) > 4 else ""
        exp = c[5] if len(c) > 5 else ""
        if not igi and not unit:
            continue
        out[head]["lines"].append({
            "code": code, "desc": clean(desc), "path": [g[1] for g in groups if g[1]],
            "unit": unit, "igi": igi, "duty": number(igi), "exp": exp})
    return {h: v for h, v in out.items() if v["lines"]}


def parse_html(text):
    rows = [cells(r) for r in re.findall(r"<tr[^>]*>(.*?)</tr>", text, re.S)]
    plain = H.unescape(re.sub(r"<[^>]+>", " ", text))
    m = REFORM.search(plain)
    if m:
        return parse_rows(rows), m.group(1)
    # fallback: the latest DOF date cited anywhere in the text
    dates = {(d[6:], d[3:5], d[:2]) for d in re.findall(r"DOF\s+(\d{2}-\d{2}-\d{4})", plain)}
    last = max(dates) if dates else None
    return parse_rows(rows), (f"{last[2]}-{last[1]}-{last[0]}" if last else "")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        doc = Path(tmp) / "ligie.doc"
        req = urllib.request.Request(DOC, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=600) as r:
            doc.write_bytes(r.read())
        subprocess.run(["soffice", "--headless", "--convert-to", "html", "--outdir", tmp, str(doc)],
                       check=True, capture_output=True, timeout=2400)
        text = (Path(tmp) / "ligie.html").read_text(encoding="utf-8", errors="replace")
    heads, reform = parse_html(text)
    lines = sum(len(v["lines"]) for v in heads.values())
    rated = sum(1 for v in heads.values() for ln in v["lines"] if ln["igi"])
    print(f"reform {reform}: {len(heads)} headings, {lines} lines, {rated} with a rate")
    if len(heads) < 1000 or lines < 6000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": PAGE, "file": DOC, "reform": reform, "fetched": fetched,
           "note": "General import duty (IGI) from the consolidated LIGIE. Applies to origins without a trade "
                   "agreement with Mexico; USMCA/T-MEC and other preferential rates, IVA, DTA and quotas are "
                   "not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Brazil: import duty (Imposto de Importação) by NCM, from the consolidated annexes to Resolução Gecex nº 272/2021.

Source: Ministério do Desenvolvimento, Indústria, Comércio e Serviços (MDIC), Camex "Tarifas vigentes", which
publishes one workbook with every annex, updated after each Gecex resolution. Read here:
  Anexo I   - Mercosur Common External Tariff (TEC) by NCM, with the full description tree
  Anexo II  - Brazilian rates that differ from the TEC (Tarifa Externa Brasileira); the applied rate
  Anexos IV, V, VI, IX, X, XI - temporary exception lists; an entry for a whole NCM (no "Ex" number, no quota)
            that is in force today replaces the rate
Writes data/br-tariff/headings.json:

  {"source", "updated", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.00", "desc": "Móveis de metal, do tipo utilizado em escritórios", "path": [...],
       "tec": "18", "duty": "16.2", "basis": "Anexo II"}]}}}

duty is the rate applied by Brazil to goods from countries without a preference (MFN) before IPI, PIS/COFINS
and ICMS. Exceptions limited to an "Ex-tarifário" or to a quota are not applied to the whole line.
"""
import io
import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

PAGE = "https://www.gov.br/mdic/pt-br/assuntos/camex/se-camex/strat/tarifas/vigentes"
OUT = Path(os.environ.get("BR_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "br-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"

HEAD = re.compile(r"^(\d{2})\.(\d{2})$")
NCM = re.compile(r"^(\d{4})\.(\d{2})(?:\.(\d{1,2}))?$")
UPDATED = re.compile(r"Atualizad[oa] até (?:a )?Resolução Gecex nº ([\d.]+), de (\d{1,2}[^,*]*\d{4})")
EXC_SHEETS = ("Anexo IV", "Anexo V ", "Anexo VI", "Anexo IX", "Anexo X ", "Anexo XI")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def workbook_url(html):
    links = re.findall(r'href="([^"]*anexos-i-a-x[^"]*\.xlsx)"', html, re.I)
    if not links:
        sys.exit("Workbook link not found on the Camex page.")
    return links[0]


def num(v):
    if v is None:
        return ""
    s = str(v).strip().replace(",", ".")
    try:
        f = float(s)
        return f"{f:g}"
    except ValueError:
        return s


def _txt(v):
    return re.sub(r"\s+", " ", str(v or "")).strip()


def parse_tec(rows):
    """Anexo I rows -> {heading: {"desc", "lines": [...]}}."""
    out, head, groups = {}, None, []
    for r in rows:
        if not r or r[0] is None:
            continue
        code, desc = _txt(r[0]), _txt(r[1] if len(r) > 1 else "")
        rate = r[2] if len(r) > 2 else None
        m = HEAD.match(code)
        if m:
            head = m.group(1) + m.group(2)
            out.setdefault(head, {"desc": desc.rstrip(".:"), "lines": []})
            groups = []
            continue
        m = NCM.match(code)
        if not m:
            continue
        if m.group(1) != head:  # a line whose heading row is missing or written differently
            head = m.group(1)
            out.setdefault(head, {"desc": "", "lines": []})
            groups = []
        dashes = len(re.match(r"^-*", desc).group(0))
        clean = desc.lstrip("- ").rstrip(":").strip()
        digits = code.replace(".", "")
        # depth: dashes for HS levels; national NCM items/subitems (no dashes) sit below them by code length
        lvl = dashes if dashes else 10 + len(digits)
        groups = [g for g in groups if g[0] < lvl]
        if len(digits) < 8 or rate in (None, ""):
            groups.append([lvl, clean])
            continue
        out[head]["lines"].append({"code": code, "desc": clean, "path": [g[1] for g in groups],
                                   "tec": num(rate), "duty": num(rate), "basis": "TEC"})
    return {h: v for h, v in out.items() if v["lines"]}


def apply_teb(heads, rows):
    """Anexo II: the applied rate where Brazil differs from the TEC."""
    teb = {}
    for r in rows:
        if r and r[0] and NCM.match(_txt(r[0])) and len(r) > 5 and r[5] not in (None, ""):
            teb[_txt(r[0])] = num(r[5])
    n = 0
    for v in heads.values():
        for ln in v["lines"]:
            if ln["code"] in teb:
                ln["duty"], ln["basis"] = teb[ln["code"]], "Anexo II"
                n += 1
    return n


def _date(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    s = _txt(v)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s[:10], fmt).date()
        except ValueError:
            pass
    return None


def apply_exceptions(heads, sheet, rows, today):
    """A whole-NCM exception (no Ex, no quota) in force today replaces the rate."""
    header, n = None, 0
    by_code = {ln["code"]: ln for v in heads.values() for ln in v["lines"]}
    for r in rows:
        cells = [_txt(c) for c in r]
        if "NCM" in cells and any(c.startswith("Alíquota") for c in cells):
            header = cells
            continue
        if not header or not r or not NCM.match(cells[0]):
            continue
        col = lambda name: next((i for i, h in enumerate(header) if h.startswith(name)), None)
        i_ex, i_rate, i_q = col("Nº"), col("Alíquota"), col("Quota")
        i_from, i_to = col("Início"), col("Término")
        ex = cells[i_ex] if i_ex is not None else "-"
        quota = cells[i_q] if i_q is not None else "-"
        if ex not in ("-", "") or quota not in ("-", ""):
            continue
        start = _date(r[i_from]) if i_from is not None else None
        end = _date(r[i_to]) if i_to is not None else None
        if (start and start > today) or (end and end < today):
            continue
        ln = by_code.get(cells[0])
        if ln and i_rate is not None and r[i_rate] not in (None, ""):
            ln["duty"], ln["basis"] = num(r[i_rate]), sheet.split(" - ")[0]
            n += 1
    return n


def parse_workbook(blob, today=None):
    import openpyxl
    today = today or date.today()
    wb = openpyxl.load_workbook(io.BytesIO(blob), read_only=True, data_only=True)
    sheets = {ws.title: [list(r) for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets}
    first = next(t for t in sheets if t.startswith("Anexo I "))
    heads = parse_tec(sheets[first])
    updated = ""
    for r in sheets[first][:4]:
        m = UPDATED.search(_txt(r[0] if r else ""))
        if m:
            updated = f"Resolução Gecex nº {m.group(1)}, {m.group(2)}"
    teb = apply_teb(heads, next(v for t, v in sheets.items() if t.startswith("Anexo II ")))
    exc = sum(apply_exceptions(heads, t, v, today) for t, v in sheets.items()
              if t.startswith(EXC_SHEETS) and not t.startswith("Anexo VIII"))
    return heads, updated, teb, exc


def main():
    page = get(PAGE).decode("utf-8", "replace")
    url = workbook_url(page)
    heads, updated, teb, exc = parse_workbook(get(url))
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"{updated}: {len(heads)} headings, {lines} lines, {teb} TEB rates, {exc} whole-line exceptions")
    if len(heads) < 1000 or lines < 9000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": PAGE, "file": url, "updated": updated, "fetched": fetched,
           "note": "Import duty (II) applied by Brazil: Mercosur TEC, Brazilian TEB rates (Anexo II) and whole-NCM "
                   "exceptions in force. Ex-tarifários, quota rates, preferences, IPI, PIS/COFINS and ICMS are not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()

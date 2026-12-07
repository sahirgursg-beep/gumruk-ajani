"""Probe 16: BR + AE xlsx contents, NO CKAN packages, ZA pdf text sample."""
import io, json, re, subprocess, urllib.request, pathlib
import openpyxl
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
REP = []
def get(u, t=300):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t); b = r.read()
    REP.append(f"== {u} -> {r.status} {len(b)}"); return b
def xl(b, n=8, find=None):
    wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)
    for ws in wb.worksheets[:12]:
        REP.append(f"  sheet {ws.title!r}")
        hit = 0
        for i, r in enumerate(ws.iter_rows(values_only=True)):
            line = " | ".join("" if c is None else str(c)[:45] for c in r[:16])
            if i < n or (find and find in line and hit < 6):
                REP.append("    " + line); hit += find in line if find else 0
            if i > 20000: break
        REP.append(f"    rows~{i}")
for name, fn in [
  ("BR", lambda: xl(get("https://www.gov.br/mdic/pt-br/assuntos/camex/estrategia-comercial/arquivos-listas/25-11-2026-anexos-i-a-x-resolucao-gecex-272-21.xlsx"), 10, "9403.10")),
  ("AE", lambda: xl(get("https://www.dubaicustoms.gov.ae/en/PoliciesAndNotices/Documents/HSCodeMaster-v3.3customers.xlsx"), 10, "940310")),
]:
    try: fn()
    except Exception as ex: REP.append(f"== {name} ERR {ex!r}")
try:
    pk = json.loads(get("https://data.toll.no/api/3/action/package_list"))["result"]
    REP.append("  NO packages: " + ", ".join(pk))
    for p in pk:
        if any(k in p for k in ("tollavgift", "tariff", "customsduty", "ratetrade", "importduty")):
            d = json.loads(get(f"https://data.toll.no/api/3/action/package_show?id={p}"))["result"]
            REP.append(f"  [{p}] {d.get('title')} | {(d.get('notes') or '')[:200]}")
            for r in d.get("resources", [])[:6]:
                REP.append(f"     {r.get('format')} {r.get('url')}")
except Exception as ex: REP.append(f"NO ERR {ex!r}")
try:
    pathlib.Path("/tmp/za.pdf").write_bytes(get("https://www.sars.gov.za/legal-lprim-ce-sch1p1chpt1-to-99-schedule-no-1-part-1-chapters-1-to-99/"))
    t = subprocess.run(["pdftotext", "-layout", "/tmp/za.pdf", "-"], capture_output=True).stdout.decode("utf-8", "replace")
    i = t.find("9403.10")
    REP.append(f"  ZA text chars {len(t)}"); REP.append(t[i-1500:i+2500])
except Exception as ex: REP.append(f"ZA ERR {ex!r}")
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/countries3.txt").write_text("\n".join(REP), encoding="utf-8")

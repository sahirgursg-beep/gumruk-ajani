"""Probe 15: open the files: NZ CusMod tar.gz, BR GECEX 272 annexes xlsx, Dubai HS master xlsx, SARS sch1p1, NO CKAN, CH TN_STRUCTURE."""
import io, json, re, tarfile, urllib.request, pathlib, html as H
import openpyxl
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
def get(u, t=300):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t); b = r.read()
    rep.append(f"== {u} -> {r.status} {r.headers.get('Content-Type')} {len(b)}"); return b
def xl(b, n=6):
    wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)
    for ws in wb.worksheets[:12]:
        rows = []
        for i, r in enumerate(ws.iter_rows(values_only=True)):
            if i >= n: break
            rows.append(" | ".join("" if c is None else str(c)[:40] for c in r[:14]))
        rep.append(f"  sheet {ws.title} max_row={ws.max_row}"); rep += ["    " + x for x in rows]
for name, fn in [
  ("NZ", lambda: (lambda b: [rep.append("  " + m.name + f" {m.size}") or None for m in tarfile.open(fileobj=io.BytesIO(b)).getmembers()] and
        [rep.append("  >" + m.name + ": " + tarfile.open(fileobj=io.BytesIO(b)).extractfile(m).read(700).decode("latin-1").replace("\n", " ⏎ ")) for m in tarfile.open(fileobj=io.BytesIO(b)).getmembers() if m.isfile()][:0])(get("https://www.customs.govt.nz/media/0nmaamqd/tariff.tar.gz"))),
  ("BR", lambda: xl(get("https://www.gov.br/mdic/pt-br/assuntos/camex/estrategia-comercial/arquivos-listas/25-11-2026-anexos-i-a-x-resolucao-gecex-272-21.xlsx"), 8)),
  ("AE", lambda: xl(get("https://www.dubaicustoms.gov.ae/en/PoliciesAndNotices/Documents/HSCodeMaster-v3.3customers.xlsx"), 8)),
  ("ZA", lambda: rep.extend("  " + H.unescape(x) for x in sorted(set(re.findall(r'href="([^"]+\.pdf[^"]*)"', get("https://www.sars.gov.za/legal-lprim-ce-sch1p1chpt1-to-99-schedule-no-1-part-1-chapters-1-to-99/").decode("utf-8","replace"))))[:10])),
  ("NO", lambda: rep.append("  " + get("https://data.toll.no/api/3/action/package_list").decode()[:3000])),
  ("CH", lambda: rep.append("  " + get("https://ocean.bazg.admin.ch/open-data-reports/TN_STRUCTURE_v1/TN_STRUCTURE_v1.csv").decode("utf-8","replace")[:1500])),
]:
    try:
        fn()
    except Exception as ex:
        rep.append(f"== {name} ERR {ex}")
# NZ file samples (separately, readable)
try:
    b = get("https://www.customs.govt.nz/media/0nmaamqd/tariff.tar.gz")
    tf = tarfile.open(fileobj=io.BytesIO(b))
    for m in tf.getmembers():
        if m.isfile():
            rep.append(f"  >> {m.name} {m.size}")
            rep.append("     " + tf.extractfile(m).read(900).decode("latin-1").replace("\r", "").replace("\n", " ⏎ "))
except Exception as ex:
    rep.append(f"NZ2 ERR {ex}")
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/countries2.txt").write_text("\n".join(rep), encoding="utf-8")

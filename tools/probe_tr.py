"""Probe 22: why Swiss numbers lack a normal rate."""
import io, urllib.request, pathlib, collections, http.client, time, openpyxl
from datetime import datetime
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
def get(u):
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=600).read()
        except Exception as e:
            time.sleep(10)
    raise SystemExit("fail")
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
b = get("https://www.bazg.admin.ch/dam/en/sd-web/vCLXp0mDCgBz/duty_rates_chapter_84_to_97.xlsx")
rep.append(f"bytes {len(b)}")
wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True)
ws = wb.worksheets[0]; rep.append(f"dims {ws.dimensions} max_row {ws.max_row}")
allc, nt, zco, grp, vd, bd = set(), set(), collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
n = 0; ex = {}
for r in ws.iter_rows(min_row=3, values_only=True):
    n += 1
    c = r[0]; allc.add(c)
    zco[repr(r[1])] += 1; grp[repr(r[10])[:12]] += 1
    if str(r[10]) == "100000":
        vd[str(r[17])[:7]] += 1; bd[str(r[18])[:7]] += 1
        nt.add(c)
    if c and str(c).startswith("9403") and len(ex) < 30:
        ex[(c, r[1], r[10], str(r[17])[:10], str(r[18])[:10])] = r[15]
rep.append(f"rows {n} codes {len(allc)} with NT {len(nt)}")
rep.append(f"zco {zco.most_common(8)}")
rep.append(f"grp {grp.most_common(8)}")
rep.append(f"NT vdat {vd.most_common(10)}")
rep.append(f"NT bdat {bd.most_common(10)}")
rep += [repr(k) + " -> " + repr(v) for k, v in ex.items()]
missing = sorted(c for c in allc if c not in nt)[:30]
rep.append(f"codes without NT row: {missing}")
(out / "p22.txt").write_text("\n".join(rep))

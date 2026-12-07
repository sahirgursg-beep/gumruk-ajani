"""Probe 12: Mexico LIGIE Word (.doc) -> HTML via LibreOffice, table rows around 9403."""
import re, subprocess, urllib.request, pathlib, html as H, time
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
u = "https://www.diputados.gob.mx/LeyesBiblio/doc/LIGIE_2022.doc"
b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=600).read()
pathlib.Path("/tmp/m.doc").write_bytes(b)
rep.append(f"{u} {len(b)}")
t0 = time.time()
subprocess.run(["soffice", "--headless", "--convert-to", "html", "--outdir", "/tmp", "/tmp/m.doc"], check=True, capture_output=True, timeout=1500)
rep.append(f"converted in {time.time() - t0:.0f}s")
h = pathlib.Path("/tmp/m.html").read_text(encoding="utf-8", errors="replace")
rows = re.findall(r"<tr[^>]*>(.*?)</tr>", h, re.S)
rep.append(f"rows {len(rows)}")
def cells(r):
    return [re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
k = next((i for i, r in enumerate(rows) if "9403.10" in r), None)
for r in rows[(k or 0) - 15:(k or 0) + 25]:
    rep.append(" | ".join(cells(r))[:300])
j = next((i for i, r in enumerate(rows) if "0101.21" in r), None)
for r in rows[(j or 0) - 5:(j or 0) + 8]:
    rep.append(" | ".join(cells(r))[:300])
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/mx2.txt").write_text("\n".join(rep), encoding="utf-8")

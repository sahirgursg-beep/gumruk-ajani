"""Probe 11: Mexico LIGIE consolidated text (with Tarifa)."""
import subprocess, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
u = "https://www.diputados.gob.mx/LeyesBiblio/pdf/LIGIE_2022.pdf"
b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=600).read()
rep.append(f"{u} {len(b)} {b[:5]!r}")
pathlib.Path("/tmp/m.pdf").write_bytes(b)
info = subprocess.run(["pdfinfo", "/tmp/m.pdf"], capture_output=True, text=True).stdout
rep.append(info)
t = subprocess.run(["pdftotext", "-layout", "/tmp/m.pdf", "-"], capture_output=True).stdout.decode("utf-8", "replace")
rep.append(f"text chars {len(t)}")
i = t.find("9403.10")
rep.append(t[i - 2500:i + 2500] if i > 0 else "no 9403.10")
j = t.find("0101.21")
rep.append(t[j - 1500:j + 1500] if j > 0 else "no 0101.21")
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/mx.txt").write_text("\n".join(rep), encoding="utf-8")

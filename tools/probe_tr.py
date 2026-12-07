"""Probe 20: Sri Lanka all chapters to text; Switzerland raw links."""
import re, urllib.request, pathlib, zipfile, io, subprocess, tarfile
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
def get(u, t=600):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
rep = []
z = zipfile.ZipFile(io.BytesIO(get("https://www.customs.gov.lk/wp-content/uploads/2026/11/Tariff-Guide-Updated-03.11.2026.zip")))
txt = pathlib.Path("/tmp/lk"); txt.mkdir(exist_ok=True)
for n in z.namelist():
    if not n.lower().endswith(".pdf"): continue
    rep.append(n)
    m = re.search(r"Chap[_ .]*(\d+)", n)
    name = (f"ch{int(m.group(1)):02d}" if m else re.sub(r"\W+", "_", n)[-40:]) + ("N" if re.search(r"Chap_?\d+N", n) else "")
    pathlib.Path("/tmp/x.pdf").write_bytes(z.read(n))
    t = subprocess.run(["pdftotext", "-layout", "/tmp/x.pdf", "-"], capture_output=True, text=True).stdout
    (txt / f"{name}.txt").write_text(t)
with tarfile.open(out / "lk.tar.gz", "w:gz") as tf:
    tf.add(txt, arcname="lk")
h = get("https://www.bazg.admin.ch/en/tares-free-data-delivery-on-customers-request").decode("utf-8", "replace")
rep.append("== CH")
rep += sorted(set(re.findall(r'(?:https?:)?[\w/.:-]*?/dam/[^"\'\s<>\\]+', h)))[:200]
rep += sorted(set(re.findall(r'[^"\'\s<>]+\.xlsx[^"\'\s<>]*', h)))[:100]
(out / "p20.txt").write_text("\n".join(rep))

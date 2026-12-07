"""Probe 6: download latest TARIC daily publication and describe its xlsx files."""
import io, re, urllib.parse, urllib.request, zipfile, pathlib
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
base = "https://ec.europa.eu/taxation_customs/dds2/taric/"
t = urllib.request.urlopen(urllib.request.Request(base + "daily_publications.jsp?Lang=en", headers=UA), timeout=120).read().decode("utf-8", "replace")
pub = re.findall(r"publicationDate=([0-9-]+ [0-9:]+)&", t)[0]
url = base + "taric_management.jsp?" + urllib.parse.urlencode({"publicationDate": pub, "message": "extract"})
for method in ("GET", "POST"):
    try:
        req = urllib.request.Request(url, headers=UA, method=method, data=b"message=extract" if method == "POST" else None)
        r = urllib.request.urlopen(req, timeout=300)
        blob = r.read()
        rep.append(f"{method} {url} -> {r.headers.get('Content-Type')} {len(blob)} bytes")
        if blob[:2] == b"PK":
            break
    except Exception as ex:
        rep.append(f"{method} failed {ex}")
if blob[:2] == b"PK":
    z = zipfile.ZipFile(io.BytesIO(blob))
    for info in z.infolist():
        rep.append(f"--- {info.filename} {info.file_size}")
        if info.filename.lower().endswith(".xlsx"):
            for sn, df in pd.read_excel(io.BytesIO(z.read(info)), sheet_name=None, header=None, dtype=str, nrows=8).items():
                rep.append(f"  sheet {sn}")
                for i in range(len(df)):
                    rep.append("   " + " | ".join("" if str(c) == "nan" else str(c)[:30] for c in df.iloc[i].tolist()))
else:
    rep.append(blob[:500].decode("utf-8", "replace"))
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/eu3.txt").write_text("\n".join(rep), encoding="utf-8")

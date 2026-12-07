"""Download the Turkish tariff files and describe their structure (sheets, header rows, sample rows)."""
import io, sys, urllib.parse, urllib.request, zipfile, pathlib
import pandas as pd
FILES = {
    "tgtc": "https://ticaret.gov.tr/data/5dee4b8813b876e93804be6f/2026 TGTC.zip",
    "rejim": "https://ticaret.gov.tr/data/68d2951f13b876c2509a480b/rejim 2026 (27-08-2026).zip",
    "igv": "https://ticaret.gov.tr/data/63bd486013b8763b44f9da6c/İGV.zip",
}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
for key, url in FILES.items():
    u = urllib.parse.quote(url, safe=":/")
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (LoadAndDuty data pipeline)"})
    blob = None
    for attempt in range(5):
        try:
            blob = urllib.request.urlopen(req, timeout=180).read(); break
        except Exception as ex:
            rep.append(f"!!! {key} attempt {attempt}: {ex}"); import time; time.sleep(10 * (attempt + 1))
    if blob is None:
        continue
    rep.append(f"=== {key} {len(blob)} bytes")
    z = zipfile.ZipFile(io.BytesIO(blob))
    for info in z.infolist():
        name = info.filename
        rep.append(f"--- file {name} {info.file_size}")
        if not name.lower().endswith((".xls", ".xlsx")):
            continue
        data = z.read(info)
        try:
            sheets = pd.read_excel(io.BytesIO(data), sheet_name=None, header=None, dtype=str, nrows=40)
        except Exception as ex:
            rep.append(f"    read error {ex}"); continue
        for sn, df in sheets.items():
            full = pd.read_excel(io.BytesIO(data), sheet_name=sn, header=None, dtype=str)
            rep.append(f"    sheet {sn!r} rows={len(full)} cols={full.shape[1]}")
            for i, row in df.head(25).iterrows():
                cells = [str(c)[:40] for c in row.tolist() if str(c) != "nan"]
                if cells: rep.append(f"      {i}: {cells}")
(out / "tr_report.txt").write_text("\n".join(rep), encoding="utf-8")
print("\n".join(rep)[:3000])

"""Probe 10: Vietnam 2026 tariff workbook (Hon Gai customs branch, Google Drive)."""
import io, urllib.request, pathlib
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
FID = "1xw13gLDwE5Syf3QMxj3u86vrjsSfNraJ"
blob = b""
for u in [f"https://drive.google.com/uc?export=download&id={FID}&confirm=t",
          f"https://docs.google.com/spreadsheets/d/{FID}/export?format=xlsx"]:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300)
        b = r.read(); rep.append(f"{u} -> {r.headers.get('Content-Type')} {len(b)} {b[:4]!r}")
        if b[:2] == b"PK":
            blob = b; break
    except Exception as ex:
        rep.append(f"!!! {u} {ex}")
if blob:
    x = pd.ExcelFile(io.BytesIO(blob))
    rep.append("sheets: " + " | ".join(x.sheet_names))
    for sn in x.sheet_names[:6]:
        df = pd.read_excel(x, sheet_name=sn, header=None, dtype=str, nrows=12)
        rep.append(f"=== {sn} cols={df.shape[1]}")
        for i in range(len(df)):
            rep.append("  " + " | ".join("" if str(c) == "nan" else str(c)[:28] for c in df.iloc[i].tolist()[:30]))
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/vn.txt").write_text("\n".join(rep), encoding="utf-8")

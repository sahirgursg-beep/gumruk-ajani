"""Second probe: positional headers for every İthalat Rejimi / İGV sheet, plus the abbreviations doc text."""
import io, re, time, urllib.parse, urllib.request, zipfile, pathlib
import pandas as pd
FILES = {
    "rejim": "https://ticaret.gov.tr/data/68d2951f13b876c2509a480b/rejim 2026 (27-08-2026).zip",
    "igv": "https://ticaret.gov.tr/data/63bd486013b8763b44f9da6c/İGV.zip",
}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def fetch(url):
    req = urllib.request.Request(urllib.parse.quote(url, safe=":/"), headers={"User-Agent": "Mozilla/5.0 (LoadAndDuty data pipeline)"})
    for a in range(6):
        try:
            return urllib.request.urlopen(req, timeout=180).read()
        except Exception as ex:
            rep.append(f"!!! {ex}"); time.sleep(15 * (a + 1))
for key, url in FILES.items():
    blob = fetch(url)
    if not blob: continue
    z = zipfile.ZipFile(io.BytesIO(blob))
    for info in z.infolist():
        name = info.filename; low = name.lower()
        if low.endswith(".docx"):
            x = zipfile.ZipFile(io.BytesIO(z.read(info))).read("word/document.xml").decode("utf-8")
            text = re.sub(r"</w:p>", "\n", x); text = re.sub(r"<[^>]+>", "", text)
            rep.append(f"=== DOCX {name}\n{text[:6000]}")
            continue
        if not low.endswith((".xls", ".xlsx")) or "liste" not in low and "igv" not in low.replace("ı","i") and "ek" not in low:
            continue
        data = z.read(info)
        for sn, df in pd.read_excel(io.BytesIO(data), sheet_name=None, header=None, dtype=str).items():
            rep.append(f"=== {key} | {name} | {sn!r} rows={len(df)} cols={df.shape[1]}")
            for i in range(min(8, len(df))):
                rep.append(f"  {i}: " + " | ".join("" if str(c) == "nan" else str(c).replace("\n", " ")[:45] for c in df.iloc[i].tolist()))
            if df.shape[1] == 0: continue
            codes = df[0].astype(str).str.replace(r"\D", "", regex=True)
            rep.append(f"  code-like rows: {(codes.str.len() >= 8).sum()}")
(out / "tr_report2.txt").write_text("\n".join(rep), encoding="utf-8")

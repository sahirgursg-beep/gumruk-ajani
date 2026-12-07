"""Probe 3: Canada customs tariff xlsx structure + EU TARIC daily-update links."""
import io, re, time, urllib.request, pathlib
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
def get(u):
    for a in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
        except Exception as ex:
            rep.append(f"!!! {u} {ex}"); time.sleep(10 * (a + 1))
ca = get("https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/2026/01-99/01-99-2026-3-eng.xlsx")
if ca:
    for sn, df in pd.read_excel(io.BytesIO(ca), sheet_name=None, header=None, dtype=str).items():
        rep.append(f"=== CA sheet {sn!r} rows={len(df)} cols={df.shape[1]}")
        for i in range(min(14, len(df))):
            rep.append("  " + " | ".join("" if str(c) == "nan" else str(c)[:40] for c in df.iloc[i].tolist()))
for u in ["https://ec.europa.eu/taxation_customs/dds2/taric/taric_consultation.jsp?Lang=en",
          "https://ec.europa.eu/taxation_customs/dds2/taric/daily_publications.jsp?Lang=en"]:
    h = get(u)
    if h:
        t = h.decode("utf-8", "replace")
        rep.append(f"=== EU {u} {len(t)}")
        rep += ["  " + x for x in sorted(set(re.findall(r'href="([^"]+)"', t))) if re.search(r"daily|zip|xls|download|circabc", x, re.I)]
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/ca_eu.txt").write_text("\n".join(rep), encoding="utf-8")

"""Probe 21: Switzerland BAZG xlsx structure."""
import urllib.request, pathlib, io, openpyxl
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
B = "https://www.bazg.admin.ch/dam/en/sd-web/"
files = ["pcDe6DdNlvTV/file_description_duty_rates.xlsx", "zl4E6TBoieGW/file_descriptiontariff8digit.xlsx",
         "F1BV6N4GlA4l/tariff_8_digit.xlsx", "x0cFz-OgqaF2/Tarifstruktur.xlsx", "vCLXp0mDCgBz/duty_rates_chapter_84_to_97.xlsx"]
rep = []
for f in files:
    b = urllib.request.urlopen(urllib.request.Request(B + f, headers=UA), timeout=600).read()
    wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True)
    rep.append(f"== {f} {len(b)} bytes sheets={wb.sheetnames}")
    for ws in wb.worksheets[:3]:
        rep.append(f" -- {ws.title}")
        n = 0
        for r in ws.iter_rows(values_only=True):
            n += 1
            if n <= (60 if "description" in f else 25) or (n % 5000 == 0):
                rep.append("   " + repr(r)[:500])
        rep.append(f"   rows={n}")
    if "84_to_97" in f:
        ws = wb.worksheets[0]
        for r in ws.iter_rows(values_only=True):
            if any(isinstance(c, str) and c.startswith("9403") for c in r if c) or any(str(c).startswith("9403") for c in r if c is not None):
                rep.append("   9403: " + repr(r)[:500])
(out / "p21.txt").write_text("\n".join(rep), encoding="utf-8")

import io, re, urllib.request, zipfile
U = "https://www.cpsc.gov/s3fs-public/CPSCGuidanceHTSListforFilingElectronicCertificates10012026.xlsx"
b = urllib.request.urlopen(urllib.request.Request(U, headers={"User-Agent": "Mozilla/5.0 (LoadAndDuty data check)"}), timeout=60).read()
print("BYTES", len(b))
z = zipfile.ZipFile(io.BytesIO(b))
wb = z.read("xl/workbook.xml").decode()
print("SHEETS", re.findall(r'<sheet [^>]*name="([^"]+)"', wb))
ss = re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S) if "xl/sharedStrings.xml" in z.namelist() else []
ss = [re.sub(r"<[^>]+>", "", s) for s in ss]
for name in sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet")):
    x = z.read(name).decode()
    rows = re.findall(r"<row[^>]*>(.*?)</row>", x, re.S)
    print("SHEET", name, "rows", len(rows))
    for r in rows[:6] + rows[-2:]:
        out = []
        for c in re.findall(r"<c ([^>]*)>(.*?)</c>", r, re.S):
            v = re.search(r"<v>(.*?)</v>", c[1]); t = re.search(r"<t[^>]*>(.*?)</t>", c[1])
            val = (ss[int(v.group(1))] if 't="s"' in c[0] and v else (v.group(1) if v else (t.group(1) if t else "")))
            out.append(val[:50])
        print("   ", out)

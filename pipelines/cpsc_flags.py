#!/usr/bin/env python3
"""CPSC eFiling HTS flags (CP1 / CP2) from the CPSC "Guidance and HTS List for Filing of Electronic Certificates".

Writes data/pga/cpsc.json: {"source", "file", "list_date", "codes": {"8712000010": ["CP2", "Bicycles"], ...}}.
CPSC publishes a new file name for each version; when it changes, update URL below (the link check
workflow and the weekly run fail loudly if the file disappears).
"""
import io, json, os, re, sys, urllib.request, zipfile
from pathlib import Path

URL = "https://www.cpsc.gov/s3fs-public/CPSCGuidanceHTSListforFilingElectronicCertificates10012026.xlsx"
PAGE = "https://www.cpsc.gov/eFiling-Document-Library"
OUT = Path(os.environ.get("PGA_DIR", Path(__file__).resolve().parent.parent / "data" / "pga"))


def cells(xml, strings):
    rows = []
    for r in re.findall(r"<row[^>]*>(.*?)</row>", xml, re.S):
        out = []
        for attrs, inner in re.findall(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", r, re.S):
            v = re.search(r"<v>(.*?)</v>", inner or "")
            t = re.search(r"<t[^>]*>(.*?)</t>", inner or "", re.S)
            if 't="s"' in attrs and v:
                out.append(strings[int(v.group(1))])
            else:
                out.append(v.group(1) if v else (t.group(1) if t else ""))
        rows.append([x.strip() for x in out])
    return rows


def parse(blob):
    z = zipfile.ZipFile(io.BytesIO(blob))
    wb = z.read("xl/workbook.xml").decode()
    names = re.findall(r'<sheet [^>]*name="([^"]+)"', wb)
    strings = [re.sub(r"<[^>]+>", "", s) for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    codes = {}
    for i, name in enumerate(names, 1):
        if name.strip() not in ("CP1", "CP2"):
            continue
        rows = cells(z.read(f"xl/worksheets/sheet{i}.xml").decode(), strings)
        head = [h.lower() for h in rows[0]]
        if not (head[0] == "pga flag" and "hts code" in head[2] and "product category" in head[3]):
            raise ValueError(f"unexpected columns in {name}: {rows[0]}")
        for r in rows[1:]:
            if len(r) < 4 or not r[2]:
                continue
            code = re.sub(r"\D", "", r[2])
            if len(code) != 10 or r[0] != name.strip():
                raise ValueError(f"bad row in {name}: {r}")
            codes[code] = [r[0], re.sub(r"\s+", " ", r[3]).strip()]
    n1 = sum(1 for v in codes.values() if v[0] == "CP1")
    n2 = len(codes) - n1
    if not (200 <= n1 <= 3000 and 50 <= n2 <= 3000):
        raise ValueError(f"unexpected counts CP1={n1} CP2={n2}")
    return codes


def list_date(url):
    m = re.search(r"(\d{2})(\d{2})(\d{4})\.xlsx$", url)
    return f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else ""


def main():
    blob = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "LoadAndDuty data pipeline (+https://loadandduty.com)"}), timeout=60).read()
    codes = parse(blob)
    data = {"source": PAGE, "file": URL, "list_date": list_date(URL), "codes": dict(sorted(codes.items()))}
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / "cpsc.json"
    new = json.dumps(data, separators=(",", ":"))
    if p.exists() and p.read_text() == new:
        print("No change.")
        return
    p.write_text(new)
    print(f"Wrote {len(codes)} CPSC-flagged HTS codes (list dated {data['list_date']})")


if __name__ == "__main__":
    sys.exit(main())

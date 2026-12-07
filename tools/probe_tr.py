"""Probe 35: ECOWAS CET documents."""
import re, urllib.request, pathlib, subprocess
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
pdfs = set()
for u in ["https://ecotis.ecowas.int/policy-development/common-external-tariff-cet/", "https://www.ecowas.int/?s=TEC",
          "https://www.ecowas.int/?s=tariff+nomenclature", "https://ecotis.ecowas.int/?s=tariff"]:
    try:
        h = get(u, 60).decode("utf-8", "replace")
        ls = sorted(set(re.findall(r'href="([^"]+)"', h)))
        rep.append(f"== {u} {len(h)}"); rep += ["  " + l for l in ls if re.search(r"tariff|cet|tec|\.pdf|\.xls|nomencl", l, re.I)][:40]
        pdfs |= {l for l in ls if l.lower().endswith((".pdf", ".xlsx", ".xls"))}
    except Exception as e:
        rep.append(f"!! {u} {e!r}")
for p in sorted(pdfs)[:8]:
    if not re.search(r"tariff|cet|tec|nomencl", p, re.I): continue
    try:
        b = get(p, 300); pathlib.Path("/tmp/x.pdf").write_bytes(b)
        t = subprocess.run(["pdftotext", "-layout", "-l", "40", "/tmp/x.pdf", "-"], capture_output=True, text=True).stdout
        rep.append(f"## {p} {len(b)} bytes, first40 {len(t)} chars, codes {len(re.findall(r'\\d{4}\\.\\d{2}\\.\\d{2}', t))}")
        i = t.find("0101.21"); rep.append(t[max(0,i-1500):i+1500] if i > 0 else t[:1500])
    except Exception as e:
        rep.append(f"!! {p} {e!r}")
(out / "p35.txt").write_text("\n".join(rep))

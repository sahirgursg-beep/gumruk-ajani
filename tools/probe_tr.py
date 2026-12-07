"""Probe 33: EAC CET (KRA updated version) and ECOWAS CET 2022 documents."""
import re, urllib.request, urllib.parse, pathlib, subprocess
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
for u in ["https://www.kra.go.ke/component/search/common", "https://www.kra.go.ke/component/search/?searchword=common%20external%20tariff",
          "https://ecotis.ecowas.int/?p=24111", "https://ecotis.ecowas.int/"]:
    try:
        h = get(u, 60).decode("utf-8", "replace")
        ls = sorted(set(re.findall(r'href="([^"]+)"', h)))
        rep.append(f"== {u} {len(h)}"); rep += ["  " + l for l in ls if re.search(r"tariff|cet|\.pdf|\.xls|tec|download", l, re.I)][:50]
    except Exception as e:
        rep.append(f"!! {u} {e!r}")
for name, u in [("eac", "https://www.kra.go.ke/images/publications/CET-2022-version-June-2023.pdf")]:
    try:
        b = get(u, 600); pathlib.Path("/tmp/e.pdf").write_bytes(b)
        t = subprocess.run(["pdftotext", "-layout", "/tmp/e.pdf", "-"], capture_output=True, text=True).stdout
        rep.append(f"{name}: {len(b)} bytes, {len(t)} chars")
        i = t.find("94.03"); (out / f"{name}_9403.txt").write_text(t[i-3000:i+6000])
        i = t.find("Abbreviations"); (out / f"{name}_abbr.txt").write_text(t[i:i+5000])
    except Exception as e:
        rep.append(f"!! {name} {e!r}")
(out / "p33.txt").write_text("\n".join(rep))

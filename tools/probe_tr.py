"""Probe 24: Bangladesh chapter PDFs; CBIC with completed chain."""
import re, ssl, urllib.request, pathlib, subprocess, json
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=180, ctx=None):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t, context=ctx).read()
h = get("https://nbr.gov.bd/budget/tariff-schedule/bangladesh-customs").decode("utf-8", "replace")
i = h.find("Select Year"); rep.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h[i:i+3000]))[:1500])
links = re.findall(r'href="(https://nbr.gov.bd/uploads/tariff_schedule/[^"]+)"[^>]*>([^<]*)<', h)
rep.append(f"links {len(links)}"); rep += [f"  {u} | {t.strip()}" for u, t in links[:12]]
rep += [f"  {u} | {t.strip()}" for u, t in links if "94" in u][:8]
for name in ["Chapter-94.pdf", "Chapter-941.pdf"]:
    try:
        pathlib.Path("/tmp/b.pdf").write_bytes(get("https://nbr.gov.bd/uploads/tariff_schedule/" + name))
        t = subprocess.run(["pdftotext", "-layout", "/tmp/b.pdf", "-"], capture_output=True, text=True).stdout
        (out / f"bd_{name}.txt").write_text(t[:25000])
        rep.append(f"{name}: {len(t)} chars")
    except Exception as e:
        rep.append(f"!! {name} {e!r}")
# CBIC with intermediate
der = get("http://crt.sectigo.com/SectigoPublicServerAuthenticationCAOVR36.crt")
pem = ssl.DER_cert_to_PEM_cert(der)
ctx = ssl.create_default_context(); ctx.load_verify_locations(cadata=pem)
for u in ["https://www.cbic.gov.in/", "https://www.cbic.gov.in/entities/cbic-content-mst/MTQwNTI%3D"]:
    try:
        b = get(u, ctx=ctx).decode("utf-8", "replace"); rep.append(f"== {u} {len(b)}")
        rep += ["  " + s for s in sorted(set(re.findall(r'src="([^"]+\.js)"', b)))[:10]]
    except Exception as e:
        rep.append(f"!! {u} {e!r}")
try:
    b = get("https://www.cbic.gov.in/", ctx=ctx).decode()
    js = [s for s in re.findall(r'src="([^"]+\.js)"', b) if "main" in s]
    for s in js[:1]:
        src = get("https://www.cbic.gov.in/" + s.lstrip("/"), ctx=ctx).decode("utf-8", "replace")
        rep.append(f"main.js {len(src)}")
        rep += sorted(set(re.findall(r'["\'](/?(?:api|entities)/[\w/\-{}]+)["\']', src)))[:120]
        rep += [m for m in sorted(set(re.findall(r'["\']([^"\']*[Tt]ariff[^"\']*)["\']', src)))][:80]
except Exception as e:
    rep.append(f"!! js {e!r}")
(out / "p24.txt").write_text("\n".join(rep))

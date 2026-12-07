"""Probe 27: CBIC tariff content tree."""
import re, ssl, urllib.request, pathlib, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36", "Accept": "application/json, text/plain, */*"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
der = urllib.request.urlopen("http://crt.sectigo.com/SectigoPublicServerAuthenticationCAOVR36.crt", timeout=60).read()
ctx = ssl.create_default_context(); ctx.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(der))
def get(u, t=120):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t, context=ctx).read()
B = "https://www.cbic.gov.in/api/"
for p in ["cbic-content-msts/69", "getContentwithDoc/69", "getContentByOrder/69", "getContentCountByParentId/69",
          "getDocument/69", "cbic-content-msts?parentId.equals=69&size=200", "getContentByOrder/Tariff-Customs"]:
    try:
        r = get(B + p); rep.append(f"== {p} {len(r)} {r[:2500]!r}")
    except Exception as e:
        rep.append(f"!! {p} {e!r}")
b = get("https://www.cbic.gov.in/").decode()
js = [s for s in re.findall(r'src="([^"]+\.js)"', b) if "main" in s][0]
src = get("https://www.cbic.gov.in/" + js).decode("utf-8", "replace")
for k in ["getContentwithDoc(", "contentwithDocUrl}", "contentUrlOrderBy}", "getContentCount}", "contentDocUrl}"]:
    for m in list(re.finditer(re.escape(k), src))[:2]:
        rep.append(f"-- {k}: " + re.sub(r"\s+", " ", src[max(0, m.start()-250):m.start()+250]))
(out / "p27.txt").write_text("\n".join(rep))

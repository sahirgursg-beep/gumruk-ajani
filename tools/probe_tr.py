"""Probe 26: CBIC content API for Tariff-Customs."""
import re, ssl, urllib.request, pathlib, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36", "Accept": "application/json, text/plain, */*"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
der = urllib.request.urlopen("http://crt.sectigo.com/SectigoPublicServerAuthenticationCAOVR36.crt", timeout=60).read()
ctx = ssl.create_default_context(); ctx.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(der))
def get(u, t=120):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t, context=ctx).read()
b = get("https://www.cbic.gov.in/").decode()
js = [s for s in re.findall(r'src="([^"]+\.js)"', b) if "main" in s][0]
src = get("https://www.cbic.gov.in/" + js).decode("utf-8", "replace")
for k in ["getContentData(", "resourceUrl", "getContentwithDoc", "getFilepath", "view-sharepoint-doc", "getDocument"]:
    ms = [m.start() for m in re.finditer(re.escape(k), src)]
    for s in [x for x in ms if "subscribe" not in src[x:x+120]][:3]:
        rep.append(f"-- {k}: " + re.sub(r"\s+", " ", src[max(0, s-200):s+600]))
cands = ["https://www.cbic.gov.in/api/getContent?id=Tariff-Customs", "https://www.cbic.gov.in/api/getContent/Tariff-Customs",
         "https://www.cbic.gov.in/api/cbic-content-msts/Tariff-Customs"]
for u in cands:
    try:
        r = get(u); rep.append(f"== {u} {len(r)} {r[:1500]!r}")
    except Exception as e:
        rep.append(f"!! {u} {e!r}")
(out / "p26.txt").write_text("\n".join(rep))

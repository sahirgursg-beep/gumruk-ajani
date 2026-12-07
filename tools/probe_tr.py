"""Probe 28: CBIC tariff documents."""
import re, ssl, urllib.request, pathlib, json, collections
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36", "Accept": "application/json, text/plain, */*"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
der = urllib.request.urlopen("http://crt.sectigo.com/SectigoPublicServerAuthenticationCAOVR36.crt", timeout=60).read()
ctx = ssl.create_default_context(); ctx.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(der))
def get(u, t=90):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t, context=ctx).read()
B = "https://www.cbic.gov.in/api/"
try:
    d = json.loads(get(B + "getContentwithDoc/Tariff-Customs", 180))
    rep.append(f"withDoc: {len(d)} items")
    years = collections.Counter(x.get("year") for x in d); rep.append(f"years {years.most_common(10)}")
    keys = collections.Counter(k for x in d for k in x); rep.append(f"keys {keys.most_common(40)}")
    for x in d[:3]:
        rep.append(json.dumps(x)[:1500])
    docs = [x for x in d if x.get("cbicDocMsts") or x.get("docs") or x.get("filePath")]
    rep.append(f"with docs {len(docs)}")
    titles = collections.Counter((x.get("parentId"), x.get("year")) for x in d)
    rep.append(f"parents {titles.most_common(15)}")
    (out / "cbic_withdoc.json").write_text(json.dumps(d)[:3_000_000])
except Exception as e:
    rep.append(f"!! withDoc {e!r}")
(out / "p28.txt").write_text("\n".join(rep))

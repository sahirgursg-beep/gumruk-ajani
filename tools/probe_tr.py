"""Probe 41: Malaysia rows for 9403 and 8471."""
import re, urllib.request, pathlib, html as H
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read().decode("utf-8", "replace")
home = get("https://ezhs.customs.gov.my/")
link = re.search(r'href="(public-tariff\?tariff=UERL[^"]+)"', home).group(1).replace("&amp;", "&")
h = get("https://ezhs.customs.gov.my/" + link)
rep = []
for code in ("9403", "8471", "0102"):
    i = h.find(f"<td>{code}</td>")
    rep.append(f"--- {code} @{i}"); rep.append(h[i-400:i+2600])
(out / "p41.txt").write_text("\n".join(rep))

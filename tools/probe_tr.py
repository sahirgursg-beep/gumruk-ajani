"""Probe 40: Malaysia PDK table structure."""
import re, urllib.request, pathlib, html as H
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
home = get("https://ezhs.customs.gov.my/").decode("utf-8", "replace")
link = re.search(r'href="(public-tariff\?tariff=UERL[^"]+)"', home).group(1).replace("&amp;", "&")
h = get("https://ezhs.customs.gov.my/" + link).decode("utf-8", "replace")
i = h.find("<table"); rep.append(f"tables {h.count('<table')} rows {h.count('<tr')}")
rep.append(h[i:i+4000])
j = h.find("9403"); rep.append("--- 9403 ---"); rep.append(h[j-2000:j+3000])
k = h.find("Perintah"); rep.append("--- title ---"); rep.append(re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h[max(0,k-500):k+800]))))
(out / "p40.txt").write_text("\n".join(rep))

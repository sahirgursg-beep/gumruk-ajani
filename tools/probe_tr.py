"""Probe 42: data endpoints for IL, PH, PK, CO, PE."""
import re, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=90):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read().decode("utf-8", "replace")
def links(u, pat, n=40):
    try:
        h = get(u); rep.append(f"== {u} {len(h)}")
        rep.extend("  " + l for l in sorted(set(re.findall(r'(?:href|src|action)="([^"]+)"', h))) if re.search(pat, l, re.I))
        return h
    except Exception as e:
        rep.append(f"!! {u} {e!r}"); return ""
links("https://shaarolami-query.customs.mof.gov.il/CustomspilotWeb/en/CustomsBook/Import/CustomsTaarifEntry", r"xls|pdf|csv|download|Book|Taarif|api|\.js")
s = get("https://finder.tariffcommission.gov.ph/js/app.js")
rep.append("PH app.js routes: " + str(sorted(set(re.findall(r"['\"`](/[a-z][\w\-/]*(?:search|tariff|code|ahtn|rate|api)[\w\-/]*)['\"`]", s)))[:60]))
rep.append("PH axios: " + str(sorted(set(re.findall(r"(?:axios\.(?:get|post)|\$\.(?:get|post|ajax))\(\s*['\"`]([^'\"`]+)", s)))[:40]))
links("https://finder.tariffcommission.gov.ph/search-by-code", r"api|search|\.js|xls")
links("https://www.fbr.gov.pk/categ/customs-tariff/51147/30859/71167", r"pdf|xls|zip|tariff|download")
links("https://www.dian.gov.co/normatividad/Normatividad/Paginas/Arancel.aspx", r"xls|pdf|zip|arancel|download")
links("https://www.sunat.gob.pe/legislacion/aduanera/arancel/", r"xls|pdf|zip|arancel")
links("https://www.customs.gov.eg/", r"tariff|xls|pdf|تعريفة")
(out / "p42.txt").write_text("\n".join(rep))

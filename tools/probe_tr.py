"""Probe 39: Malaysia ezHS public tariff (PDK = Customs Duties Order)."""
import re, urllib.request, pathlib, json, http.cookiejar
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def get(u, t=180, data=None, hdr=None):
    return op.open(urllib.request.Request(u, data=data, headers={**UA, **(hdr or {})}), timeout=t).read()
home = get("https://ezhs.customs.gov.my/").decode("utf-8", "replace")
link = re.search(r'href="(public-tariff\?tariff=UERL[^"]+)"', home).group(1).replace("&amp;", "&")
h = get("https://ezhs.customs.gov.my/" + link).decode("utf-8", "replace")
rep.append(f"page {len(h)}")
rep.append(re.sub(r"\s+", " ", re.sub(r"<script.*?</script>", "", h, flags=re.S))[:3000])
scripts = re.findall(r"<script[^>]*>(.*?)</script>", h, re.S)
for s in scripts:
    if re.search(r"ajax|url|DataTable", s):
        rep.append("SCRIPT: " + re.sub(r"\s+", " ", s)[:3000])
rep += ["L " + l for l in sorted(set(re.findall(r'(?:href|src)="([^"]+)"', h))) if re.search(r"xls|pdf|csv|download|tariff|ajax", l, re.I)][:30]
(out / "p39.txt").write_text("\n".join(rep))

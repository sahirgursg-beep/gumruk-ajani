"""Probe 36: Ghana GRA HS code search backend."""
import re, urllib.request, pathlib, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=120, data=None, hdr=None):
    return urllib.request.urlopen(urllib.request.Request(u, data=data, headers={**UA, **(hdr or {})}), timeout=t).read()
h = get("https://gra.gov.gh/customs/hs_code/").decode("utf-8", "replace")
rep.append(f"page {len(h)}")
i = h.find("CTN"); rep.append(re.sub(r"\s+", " ", h[max(0, i-3000):i+4000]))
rep += sorted(set(re.findall(r'(?:src|href|action)="([^"]*(?:hs|ctn|tariff|ajax|api|json|csv|xls)[^"]*)"', h, re.I)))[:40]
rep += sorted(set(re.findall(r"(?:url|ajaxurl|action)\s*[:=]\s*['\"]([^'\"]+)['\"]", h)))[:40]
(out / "p36.txt").write_text("\n".join(rep))

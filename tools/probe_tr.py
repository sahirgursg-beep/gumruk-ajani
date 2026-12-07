"""Probe 38: Philippines PTF, Malaysia ezHS, Pakistan FBR tariff sources."""
import re, urllib.request, pathlib, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=90):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
for u in ["https://finder.tariffcommission.gov.ph/", "https://ezhs.customs.gov.my/", "https://www.fbr.gov.pk/Categ/Customs-Tariff/51147/30859/131181"]:
    try:
        h = get(u).decode("utf-8", "replace"); rep.append(f"== {u} {len(h)}")
        rep += ["  L " + l for l in sorted(set(re.findall(r'(?:href|src)="([^"]+)"', h))) if re.search(r"\.js|api|tariff|xls|pdf|download|search", l, re.I)][:30]
        rep += ["  U " + l for l in sorted(set(re.findall(r"['\"](/?api/[^'\"]+|https?://[^'\"]*api[^'\"]*)['\"]", h)))][:20]
        for js in [l for l in re.findall(r'src="([^"]+\.js[^"]*)"', h) if not re.search(r"jquery|bootstrap|google|gtag|cdn", l)][:4]:
            src = js if js.startswith("http") else re.match(r"https?://[^/]+", u).group(0) + "/" + js.lstrip("/")
            try:
                s = get(src).decode("utf-8", "replace")
                apis = sorted(set(re.findall(r"['\"`](/?(?:api|ajax|search|tariff)[\w/\-.?=&{}$]*)['\"`]", s)))[:40]
                rep.append(f"  JS {src} {len(s)}: {apis}")
            except Exception as e:
                rep.append(f"  !! js {src} {e!r}")
    except Exception as e:
        rep.append(f"!! {u} {e!r}")
(out / "p38.txt").write_text("\n".join(rep))

"""Probe 23: Bangladesh tariff files; India CBIC certificate chain."""
import re, urllib.request, pathlib, subprocess, ssl, traceback
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=120, ctx=None):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t, context=ctx).read()
for u in ["https://bangladeshcustoms.gov.bd/trade_info/operating_center", "https://nbr.gov.bd/budget/tariff-schedule/bangladesh-customs",
          "https://bangladeshcustoms.gov.bd/trade_info/first_schedule"]:
    try:
        h = get(u).decode("utf-8", "replace")
        rep.append(f"== {u} {len(h)}")
        ls = sorted(set(re.findall(r'(?:href|src|action)="([^"]+)"', h)))
        rep += ["  " + l for l in ls if re.search(r"\.(pdf|xlsx?|csv|zip)|tariff|chapter|api|json|ajax", l, re.I)][:80]
        rep += ["  JS: " + m for m in re.findall(r"(?:url|fetch|ajax)\s*[:(]\s*['\"]([^'\"]+)", h)][:20]
    except Exception as e:
        rep.append(f"!! {u}: {e!r}")
# India: chain
r = subprocess.run("echo | openssl s_client -connect www.cbic.gov.in:443 -servername www.cbic.gov.in -showcerts 2>&1 | head -60", shell=True, capture_output=True, text=True)
rep.append("== openssl"); rep.append(r.stdout[:4000])
r = subprocess.run("echo | openssl s_client -connect www.cbic.gov.in:443 -servername www.cbic.gov.in 2>/dev/null | openssl x509 -noout -text | grep -A2 'Authority Information Access'", shell=True, capture_output=True, text=True)
rep.append("== AIA"); rep.append(r.stdout)
(out / "p23.txt").write_text("\n".join(rep))

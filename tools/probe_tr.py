"""Probe 25: NBR year selection; bangladeshcustoms operative tariff; CBIC tariff call."""
import re, ssl, urllib.request, urllib.parse, pathlib, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=180, ctx=None, data=None, hdr=None):
    return urllib.request.urlopen(urllib.request.Request(u, data=data, headers={**UA, **(hdr or {})}), timeout=t, context=ctx).read()
h = get("https://nbr.gov.bd/budget/tariff-schedule/bangladesh-customs").decode("utf-8", "replace")
i = h.find("tariff_schedule_by_year"); rep.append("JS: " + h[max(0, i-1500):i+1500])
i = h.find("Select Year"); rep.append("SEL: " + h[i-200:i+1200])
i = h.find("Chapter-94.pdf"); rep.append("CTX94: " + h[i-1500:i+300])
for u in ["https://nbr.gov.bd/frontend_controllers/budget_controller/tariff_schedule_by_year/bangladesh-customs"]:
    for data in [b"year=2026-2027", b"tariff_year=2026-2027", None]:
        try:
            b = get(u, data=data, hdr={"X-Requested-With": "XMLHttpRequest", "Content-Type": "application/x-www-form-urlencoded"})
            rep.append(f"== {u} {data} {len(b)}: {b[:600]!r}")
        except Exception as e:
            rep.append(f"!! {u} {data} {e!r}")
for u in ["https://bangladeshcustoms.gov.bd/trade_info/operating_center", "http://bangladeshcustoms.gov.bd/trade_info/operating_center"]:
    try:
        b = get(u, t=90).decode("utf-8", "replace"); rep.append(f"== {u} {len(b)}")
        rep += ["  " + l for l in sorted(set(re.findall(r'(?:href|src)="([^"]+)"', b))) if re.search(r"pdf|xls|tariff|operat|api|js", l, re.I)][:40]
    except Exception as e:
        rep.append(f"!! {u} {e!r}")
der = get("http://crt.sectigo.com/SectigoPublicServerAuthenticationCAOVR36.crt")
ctx = ssl.create_default_context(); ctx.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(der))
b = get("https://www.cbic.gov.in/", ctx=ctx).decode()
js = [s for s in re.findall(r'src="([^"]+\.js)"', b) if "main" in s][0]
src = get("https://www.cbic.gov.in/" + js, ctx=ctx).decode("utf-8", "replace")
for k in ["gettariffData", "getContentData(", "cbic-tariff", "tariff"]:
    for m in list(re.finditer(re.escape(k), src))[:3]:
        rep.append(f"-- {k}: " + src[max(0, m.start()-300):m.start()+700].replace("\n", " "))
(out / "p25.txt").write_text("\n".join(rep))

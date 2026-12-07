"""Probe 30: reachability of candidate official tariff sources from GitHub runners."""
import urllib.request, pathlib, time, re
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
C = {
 "PH finder": "https://finder.tariffcommission.gov.ph/",
 "MY ezhs": "https://ezhs.customs.gov.my/",
 "TH customs": "https://www.customs.go.th/",
 "ID insw": "https://insw.go.id/",
 "IL shaarolami": "https://shaarolami-query.customs.mof.gov.il/CustomspilotWeb/en/CustomsBook/Import/CustomsTaarifEntry",
 "IL gov": "https://www.gov.il/en/service/2customs-tariff",
 "CO dian": "https://www.dian.gov.co/",
 "CL aduana": "https://www.aduana.cl/",
 "PE sunat": "https://www.sunat.gob.pe/",
 "AR arca": "https://www.afip.gob.ar/",
 "UA data": "https://data.gov.ua/api/3/action/package_search?q=%D0%A3%D0%9A%D0%A2%20%D0%97%D0%95%D0%94&rows=5",
 "ECOWAS": "https://www.ecowas.int/",
 "EAC": "https://www.eac.int/",
 "EG": "https://www.customs.gov.eg/",
 "MA adii": "https://www.douane.gov.ma/",
 "SG": "https://www.customs.gov.sg/",
 "TW mof": "https://portal.sw.nat.gov.tw/",
 "KE kra": "https://www.kra.go.ke/",
 "GH gra": "https://gra.gov.gh/",
 "PK fbr": "https://www.fbr.gov.pk/",
 "IN icegate": "https://www.icegate.gov.in/",
}
rep = []
for k, u in C.items():
    t = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25)
        b = r.read(200000)
        title = re.search(rb"<title[^>]*>(.*?)</title>", b, re.S)
        rep.append(f"OK  {k:14} {r.status} {len(b):7} {time.time()-t:5.1f}s {title.group(1).strip()[:80] if title else b[:120]!r}")
    except Exception as e:
        rep.append(f"ERR {k:14} {time.time()-t:5.1f}s {e!r}"[:200])
(out / "p30.txt").write_text("\n".join(rep))

"""Probe 14: official tariff sources for the next countries: reachability + download links."""
import re, urllib.request, pathlib, html as H
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
PAGES = {
 "NZ": "https://www.customs.govt.nz/business/tariffs/tariff-classifications-and-rates",
 "NO1": "https://data.toll.no/dataset/a8e6c32e-76ac-468b-a678-29ada2c1147f/resource/ae8554b5-0c1c-4ecc-a251-5e8fc4cf033f/download/tollavgiftssats.json",
 "NO2": "https://data.toll.no/dataset/c35808a0-6d4e-4db8-8020-41e559ac318b/resource/1cff873e-9919-41a0-a2f2-a06944247651/download/propertydescription_customstariffstructure.csv",
 "NO3": "https://data.toll.no/",
 "ZA": "https://www.sars.gov.za/legal-counsel/primary-legislation/schedules-to-the-customs-and-excise-act-1964/",
 "NG": "https://customs.gov.ng/",
 "AU": "https://www.abf.gov.au/importing-exporting-and-manufacturing/tariff-classification/current-tariff/schedule-3",
 "BR": "https://www.gov.br/mdic/pt-br/assuntos/camex/se-camex/strat/tarifas/vigentes",
 "AE": "https://www.dubaicustoms.gov.ae/en/CustomsInformation/Pages/IntegratedCustomsTariff.aspx",
 "CH1": "https://opendata.swiss/en/perma/BAZG_TN@eidgenoessische_zollverwaltung_ezv",
 "CH2": "https://www.ezv.admin.ch/ezv/en/home/information-companies/customs-tariff---tares/datenlieferungen.html",
 "LK": "https://www.customs.gov.lk/customs-tiff/import-tariff/",
 "BD": "https://nbr.gov.bd/budget/tariff-schedule/",
 "IN": "https://www.cbic.gov.in/",
 "SA": "https://zatca.gov.sa/en/RulesRegulations/Taxes/Pages/Integrated-Tarrifs.aspx",
}
rep = []
for k, u in PAGES.items():
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
        b = r.read(); ct = r.headers.get("Content-Type", "")
        rep.append(f"== {k} {u} -> {r.status} {ct} {len(b)}")
        if "html" in ct:
            t = b.decode("utf-8", "replace")
            links = sorted(set(H.unescape(x) for x in re.findall(r'href="([^"]+)"', t)
                               if re.search(r"\.(xlsx?|zip|csv|json|xml|pdf)(\?|$)|tarif|tariff|download|cusmod|schedule", x, re.I)))
            rep += ["   " + l for l in links[:60]]
        else:
            rep.append("   " + b[:600].decode("utf-8", "replace").replace("\n", " ")[:600])
    except Exception as ex:
        rep.append(f"== {k} {u} -> ERR {ex}")
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/countries.txt").write_text("\n".join(rep), encoding="utf-8")

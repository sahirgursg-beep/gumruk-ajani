"""Probe 31: Ukraine UKT ZED datasets; ECOWAS/EAC CET documents."""
import urllib.request, urllib.parse, pathlib, json, re, io
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
for q in ["УКТ ЗЕД", "митний тариф", "ставки ввізного мита"]:
    d = json.loads(get("https://data.gov.ua/api/3/action/package_search?rows=10&q=" + urllib.parse.quote(q)))
    for p in d["result"]["results"]:
        rep.append(f"== [{q}] {p['name']} | {p['title']} | org={p.get('organization',{}).get('title')} | modified={p.get('metadata_modified')}")
        for r in p.get("resources", [])[:6]:
            rep.append(f"    {r.get('format')} {r.get('name')} {r.get('url')} {r.get('last_modified') or r.get('created')}")
for u, pat in [("https://www.ecowas.int/?s=common+external+tariff", r"href=\"([^\"]+)\""),
               ("https://www.eac.int/customs/common-external-tariff", r"href=\"([^\"]+)\"")]:
    try:
        h = get(u, 60).decode("utf-8", "replace")
        ls = sorted(set(l for l in re.findall(pat, h) if re.search(r"tariff|cet|\.pdf|\.xls", l, re.I)))
        rep.append(f"== {u}"); rep += ["  " + l for l in ls[:40]]
    except Exception as e:
        rep.append(f"!! {u} {e!r}")
(out / "p31.txt").write_text("\n".join(rep))

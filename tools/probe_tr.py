"""Probe 32: Ukraine duty rates CSV; UKT ZED nomenclature with descriptions."""
import urllib.request, urllib.parse, pathlib, json, io, csv
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
b = get("https://data.gov.ua/dataset/094e07c8-aa6c-42eb-9f68-edd0661e4fcb/resource/e006a64a-98f9-4074-9c3d-08da9db38e7a/download/dutyrates.csv")
rep.append(f"dutyrates {len(b)} bytes")
t = b.decode("utf-8-sig", "replace").splitlines()
rep.append(f"lines {len(t)}"); rep += t[:25]
rep += [l for l in t if l.startswith(("9403", '"9403'))][:15]
p = json.loads(get("https://data.gov.ua/api/3/action/package_show?id=duty-rates"))["result"]
rep.append("NOTES: " + (p.get("notes") or "")[:1500])
for r in p["resources"]:
    rep.append(f"  RES {r.get('format')} {r.get('name')} {r.get('url')} {r.get('description','')[:300]}")
for q in ["УКТЗЕД класифікатор", "номенклатура УКТ ЗЕД", "scsu"]:
    d = json.loads(get("https://data.gov.ua/api/3/action/package_search?rows=20&q=" + urllib.parse.quote(q)))
    for x in d["result"]["results"]:
        rep.append(f"== [{q}] {x['name']} | {x['title'][:120]} | {x.get('metadata_modified')}")
        for r in x.get("resources", [])[:4]:
            rep.append(f"    {r.get('format')} {r.get('name')} {r.get('url')}")
(out / "p32.txt").write_text("\n".join(rep))

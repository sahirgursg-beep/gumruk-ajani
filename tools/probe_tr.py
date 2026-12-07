"""Probe 17: samples of NZ CusMod (heading 9403) and NO JSON."""
import io, json, tarfile, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
REP = []
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300).read()
tf = tarfile.open(fileobj=io.BytesIO(get("https://www.customs.govt.nz/media/0nmaamqd/tariff.tar.gz")))
for name in ("Tariff_Details.csv", "Tariff_Rates.csv"):
    lines = tf.extractfile(name).read().decode("latin-1").splitlines()
    REP.append(f"== {name} {len(lines)} lines")
    REP.append(lines[0])
    sel = [l for l in lines if l.startswith("94~03~") and ("2026" in l or "Dec 31 9999" in l or "~~" in l)]
    REP += sel[:40]
    groups = {}
    if name == "Tariff_Rates.csv":
        for l in lines[1:]:
            g = l.split("~")[5]; groups[g] = groups.get(g, 0) + 1
        REP.append("rate groups: " + json.dumps(groups))
        exp = {}
        for l in lines[1:]:
            e = l.split("~")[7][:11]; exp[e[-4:]] = exp.get(e[-4:], 0) + 1
        REP.append("expiry years: " + json.dumps(dict(sorted(exp.items())[-8:])))
for u in ["https://data.toll.no/dataset/6350e783-b989-4c7c-9ec0-de2dcb97363c/resource/68f78255-cbb0-4e75-86b1-3d5928816903/download/tolltariffstruktur.json",
          "https://data.toll.no/dataset/6243277c-891e-4088-be79-0456d589d033/resource/876e3a41-7a9c-438a-8592-137547a9263c/download/tollavgiftssats.json",
          "https://data.toll.no/dataset/4e6ec703-ca3c-4aad-b7f2-d9e45da21e0a/resource/b8595e94-71d8-41fc-9c83-9ce5980685ad/download/customstariffstructure.json"]:
    b = get(u); REP.append(f"== {u.split('/')[-1]} {len(b)}")
    t = b.decode("utf-8", "replace"); i = t.find("9403")
    REP.append(t[:1500]); REP.append("...9403: " + t[max(0, i-800):i+1500])
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/nznosample.txt").write_text("\n".join(REP), encoding="utf-8")

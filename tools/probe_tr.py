"""Probe 18: Norway chapter 28 structure."""
import json, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
u = "https://data.toll.no/dataset/4e6ec703-ca3c-4aad-b7f2-d9e45da21e0a/resource/b8595e94-71d8-41fc-9c83-9ce5980685ad/download/customstariffstructure.json"
t = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300).read())
rep = []
def keys(o, depth=0, path=""):
    if depth > 4: return
    if isinstance(o, dict):
        rep.append("  " * depth + f"{path} type={o.get('type')} id={o.get('id')} keys={sorted(o.keys())}")
        for k, v in o.items():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                for x in v[:2]:
                    keys(x, depth + 1, k)
for sec in t["sections"]:
    for ch in sec["chapters"]:
        if ch.get("id") in ("28", "72"):
            keys(ch)
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/no28.txt").write_text("\n".join(rep), encoding="utf-8")

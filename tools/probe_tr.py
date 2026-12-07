"""Probe 29: Taiwan tariff open data."""
import re, urllib.request, pathlib, json, io, zipfile, csv
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
for ds in ("80871", "23994"):
    try:
        d = json.loads(get(f"https://data.gov.tw/api/v2/rest/dataset/{ds}"))
        res = d.get("result", d)
        rep.append(f"== {ds}: {json.dumps(res, ensure_ascii=False)[:2500]}")
        for dist in res.get("distribution", []):
            u = dist.get("resourceDownloadUrl") or dist.get("downloadURL")
            if not u: continue
            try:
                b = get(u)
                rep.append(f"  got {u} {len(b)} bytes head={b[:300]!r}")
                (out / f"tw_{ds}_{len(rep)}.bin").write_bytes(b[:400000])
            except Exception as e:
                rep.append(f"  !! {u} {e!r}")
    except Exception as e:
        rep.append(f"!! {ds} {e!r}")
(out / "p29.txt").write_text("\n".join(rep))

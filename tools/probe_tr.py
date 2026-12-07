"""Probe 4: CIRCABC TARIC library listing via the public REST service."""
import json, re, time, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)", "Accept": "application/json"}
rep = []
def get(u):
    try:
        return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
    except Exception as ex:
        rep.append(f"!!! {u} {ex}")
ROOT = "64db9d0f-e7c9-4084-afe9-f47e70e53c10"
for u in [f"https://circabc.europa.eu/service/circabc/nodes/{ROOT}/children?limit=100",
          f"https://circabc.europa.eu/service/circabc/nodes/{ROOT}",
          "https://ec.europa.eu/taxation_customs/dds2/taric/daily_publications.jsp?Lang=en"]:
    b = get(u)
    if not b: continue
    t = b.decode("utf-8", "replace")
    rep.append(f"=== {u} {len(t)}")
    if u.endswith("Lang=en"):
        rep += ["  " + x for x in re.findall(r"[^\"'\s<>]*(?:\.zip|\.xlsx|download)[^\"'\s<>]*", t)][:40]
        rep.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[:3000])
    else:
        rep.append(t[:6000])
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/eu.txt").write_text("\n".join(rep), encoding="utf-8")

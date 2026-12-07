"""Probe 13: CBP CROSS rulings API."""
import json, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)", "Accept": "application/json"}
rep = []
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
        b = r.read(); rep.append(f"GET {u} -> {r.status} {r.headers.get('Content-Type')} {len(b)}"); return b
    except Exception as ex:
        rep.append(f"GET {u} -> ERR {ex}"); return b""
for u in ["https://rulings.cbp.gov/api/search?term=9403.10&collection=ALL&pageSize=5&page=1&sortBy=RELEVANCE",
          "https://rulings.cbp.gov/api/search?term=office%20desk&collection=ALL&pageSize=5&page=1&sortBy=DATE_DESC",
          "https://rulings.cbp.gov/api/stat/lists",
          "https://rulings.cbp.gov/api/ruling/N338000",
          "https://rulings.cbp.gov/api/search?term=*&collection=NY&pageSize=100&page=1&sortBy=DATE_DESC",
          "https://rulings.cbp.gov/robots.txt"]:
    b = get(u)
    rep.append(b[:1500].decode("utf-8", "replace"))
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/cross.txt").write_text("\n".join(rep), encoding="utf-8")

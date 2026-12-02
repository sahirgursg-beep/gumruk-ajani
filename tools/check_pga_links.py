import sys, urllib.request
sys.path.insert(0, "site")
import pga
urls = sorted({r[3] for r in pga.RULES})
bad = 0
for u in urls:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (LoadAndDuty link check)"}), timeout=40)
        print("LINK", r.status, u, "->", r.geturl())
    except Exception as ex:
        bad += 1
        print("LINK FAIL", u, ex)
print("BAD", bad)

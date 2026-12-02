import re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (LoadAndDuty data check)"}
for u in ["https://www.fda.gov/industry/import-basics/harmonized-tariff-schedule-and-fd-flags",
          "https://www.cpsc.gov/eFiling-Document-Library"]:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode("utf-8", "replace")
        print("OK", u, len(h))
        for m in re.finditer(r'href="([^"]+)"[^>]*>(.*?)</a>', h, re.S):
            t = re.sub(r"<[^>]+>|\s+", " ", m.group(2)).strip()
            if re.search(r"(?i)\.(xlsx?|csv|pdf|zip)|/media/|download", m.group(1)) and re.search(r"(?i)hts|flag|tariff|list|efiling", m.group(1) + t):
                print("  LINK", m.group(1), "|", t[:110])
        for m in re.finditer(r"(?i)(content current as of|last updated|updated)[^<]{0,40}", h):
            print("  DATE", re.sub(r"\s+", " ", m.group(0))[:80]); break
    except Exception as ex:
        print("ERR", u, ex)

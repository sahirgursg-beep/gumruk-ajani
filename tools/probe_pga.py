import re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (LoadAndDuty data check)"}
for u in ["https://www.cbp.gov/document/guidance/ace-harmonized-tariff-schedule-hts-partner-government-agency-pga-cross-reference",
          "https://www.cbp.gov/document/guidance/agency-tariff-code-agency-program-cross-reference",
          "https://www.cbp.gov/trade/automated/catair"]:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode("utf-8", "replace")
        print("OK", u, len(h))
        for m in re.finditer(r'href="([^"]+\.(?:xlsx?|csv|pdf|zip)[^"]*)"[^>]*>(.*?)</a>', h, re.S):
            t = re.sub(r"<[^>]+>|\s+", " ", m.group(2)).strip()
            if re.search(r"(?i)pga|tariff|hts|flag", m.group(1) + t):
                print("  LINK", m.group(1), "|", t[:100])
        for m in re.finditer(r"(?i)(last (?:modified|updated)|updated)[^<]{0,60}", h):
            print("  DATE", m.group(0)[:80]); break
    except Exception as ex:
        print("ERR", u, ex)

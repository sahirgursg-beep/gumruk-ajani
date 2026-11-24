"""Check forwarder websites: status, final URL, page title and candidate contact / office-finder links.
Usage: python tools/check_links.py > links.json   (needs network; run in GitHub Actions)"""
import json, re, sys, urllib.request, concurrent.futures as cf
from html import unescape
from urllib.parse import urljoin, urlparse
sys.path.insert(0, "site")
from forwarders_data import COMPANIES, FIND

UA = "Mozilla/5.0 (compatible; LoadAndDutyLinkCheck/1.0; +https://loadandduty.com/about/)"
KEY = re.compile(r"(contact|locat|office|branch|network|find|where-we|worldwide|kontakt|iletisim|subeler)", re.I)

def check(c):
    url = c[5]
    out = {"slug": c[1], "url": url}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html", "Accept-Language": "en"})
        with urllib.request.urlopen(req, timeout=25) as r:
            out["status"], out["final"] = r.status, r.geturl()
            html = r.read(600000).decode("utf-8", "replace")
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
        out["title"] = unescape(re.sub(r"\s+", " ", m.group(1))).strip()[:120] if m else ""
        host = urlparse(out["final"]).netloc.split(":")[0].removeprefix("www.")
        cands = []
        for href, text in re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
            t = re.sub(r"<[^>]+>|\s+", " ", unescape(text)).strip()
            if KEY.search(href) or KEY.search(t):
                u = urljoin(out["final"], href)
                if host in urlparse(u).netloc and u not in [x[0] for x in cands]:
                    cands.append((u, t[:60]))
        out["links"] = cands[:12]
    except urllib.error.HTTPError as ex:
        out["status"], out["final"] = ex.code, ex.url
    except Exception as ex:
        out["status"], out["error"] = 0, str(ex)[:120]
    return out

with cf.ThreadPoolExecutor(12) as ex:
    res = list(ex.map(check, COMPANIES))
    res += [dict(r, slug='find:' + r['slug']) for r in ex.map(check, [(None, k, None, None, None, v) for k, v in FIND.items()])]
json.dump(res, sys.stdout, ensure_ascii=False, indent=1)

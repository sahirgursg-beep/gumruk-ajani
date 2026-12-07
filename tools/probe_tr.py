"""Probe 7: Japan tariff HTML structure; China MOF PDF size; Korea data.go.kr page."""
import re, urllib.request, pathlib, html
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
def get(u):
    try:
        return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
    except Exception as ex:
        rep.append(f"!!! {u} {ex}"); return b""
idx = get("https://www.customs.go.jp/english/tariff/").decode("utf-8", "replace")
folders = sorted(set(re.findall(r'(\d{4}_\d{2}_\d{2})/index', idx)))
rep.append("JP folders: " + " ".join(folders[-6:]))
latest = folders[-1] if folders else "2026_10_31"
t = get(f"https://www.customs.go.jp/english/tariff/{latest}/data/e_94.htm").decode("utf-8", "replace")
rep.append(f"JP e_94 {len(t)} chars")
rows = re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)
rep.append(f"rows {len(rows)}")
for r in rows[:60]:
    cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
    rep.append(" | ".join(cells)[:300])
rep.append("RAW sample: " + t[t.find("9403"):t.find("9403") + 3000] if "9403" in t else "no 9403")
cn = get("https://gss.mof.gov.cn/gzdt/zhengcefabu/202512/P020251231607833453633.pdf")
rep.append(f"CN pdf {len(cn)} bytes head {cn[:8]!r}")
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/jp.txt").write_text("\n".join(rep), encoding="utf-8")
if cn[:4] == b"%PDF":
    pathlib.Path("probe/cn_2026.pdf").write_bytes(cn)

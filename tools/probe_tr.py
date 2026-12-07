"""Probe 8: Korea (data.go.kr HS file, customs.go.kr rate page), Vietnam (trungtamwto file link)."""
import re, urllib.request, pathlib, html
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
def get(u, n=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120)
        b = r.read()
        rep.append(f"GET {u} -> {r.status} {r.headers.get('Content-Type')} {len(b)}")
        return b
    except Exception as ex:
        rep.append(f"!!! {u} {ex}"); return b""
t = get("https://www.data.go.kr/data/15049722/fileData.do").decode("utf-8", "replace")
rep += ["  link " + x for x in sorted(set(re.findall(r"(fileDownload[^\"' ]*|atchFileId[^\"' &]*|fileDetailSn[^\"' &]*|/cmm/[^\"' ]+)", t)))[:20]]
rep.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))[:1500])
k = get("https://www.customs.go.kr/ftaportalkor/ad/ftaCnvn/AllTariffRate.do?hsNo=9403601000").decode("utf-8", "replace")
i = k.find("<table")
rep.append(re.sub(r"\s+", " ", k[i:i + 4000]))
v = get("https://trungtamwto.vn/chuyen-de/31581-bieu-thue-xuat-nhap-khau-viet-nam-nam-2026").decode("utf-8", "replace")
rep += ["  vlink " + x for x in sorted(set(re.findall(r'href="([^"]+)"', v))) if re.search(r"drive|xls|zip|download|file|bieu", x, re.I)][:30]
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/kr_vn.txt").write_text("\n".join(rep), encoding="utf-8")

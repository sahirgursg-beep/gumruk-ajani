"""Probe 9: data.go.kr file download ids; trungtamwto 2026 file link."""
import re, urllib.request, pathlib
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180)
        b = r.read(); rep.append(f"GET {u[:150]} -> {r.status} {r.headers.get('Content-Type')} {r.headers.get('Content-Disposition')} {len(b)}"); return b
    except Exception as ex:
        rep.append(f"!!! {u[:150]} {ex}"); return b""
t = get("https://www.data.go.kr/data/15049722/fileData.do").decode("utf-8", "replace")
for m in list(re.finditer(r"atchFileId", t))[:4]:
    rep.append("  ctx: " + re.sub(r"\s+", " ", t[m.start() - 200:m.start() + 200]))
ids = sorted(set(re.findall(r"FILE_\d{9,}", t)))
rep.append("ids " + " ".join(ids))
pathlib.Path("probe").mkdir(exist_ok=True)
for i in ids[:2]:
    for sn in ("1", "0"):
        b = get(f"https://www.data.go.kr/cmm/cmm/fileDownload.do?atchFileId={i}&fileDetailSn={sn}")
        if b:
            rep.append("   head " + repr(b[:120]))
            pathlib.Path(f"probe/kr_{i}_{sn}.bin").write_bytes(b[:5_000_000])
v = get("https://trungtamwto.vn/chuyen-de/31581-bieu-thue-xuat-nhap-khau-viet-nam-nam-2026").decode("utf-8", "replace")
i = v.find("LINK FILE")
rep.append("VN ctx: " + (v[i - 300:i + 800] if i > 0 else "none"))
pathlib.Path("probe/p9.txt").write_text("\n".join(rep), encoding="utf-8")

"""Probe 19: Switzerland (BAZG xlsx), Sri Lanka (NITG zip), India (CBIC)."""
import re, ssl, urllib.request, pathlib, zipfile, io, subprocess, traceback
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
def get(u, t=300):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
def links(u, pat):
    try:
        h = get(u).decode("utf-8", "replace")
        ls = sorted(set(re.findall(r'href="([^"]+)"', h)))
        rep.append(f"== {u} ({len(h)} chars)")
        rep.extend("  " + l for l in ls if re.search(pat, l, re.I))
        return [l for l in ls if re.search(pat, l, re.I)]
    except Exception as e:
        rep.append(f"!! {u}: {e!r}"); return []
# Switzerland
ch = links("https://www.bazg.admin.ch/en/tares-free-data-delivery-on-customers-request", r"xlsx|xls|dam")
for l in ch:
    if "xlsx" in l.lower() or "/dam/" in l:
        u = l if l.startswith("http") else "https://www.bazg.admin.ch" + l
        try:
            b = get(u)
            rep.append(f"  got {u} {len(b)} bytes")
            if len(b) > 1_000_000:
                import openpyxl
                wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True)
                for ws in wb.worksheets[:2]:
                    rep.append(f"   sheet {ws.title}")
                    for i, r in enumerate(ws.iter_rows(values_only=True)):
                        rep.append("    " + repr(r)[:400])
                        if i > 12: break
                break
        except Exception as e:
            rep.append(f"  !! {u}: {e!r}")
# Sri Lanka
lk = links("https://www.customs.gov.lk/duty-changes/import-tariff/", r"\.zip|\.pdf")
for l in lk:
    if l.lower().endswith(".zip"):
        try:
            b = get(l, 600); z = zipfile.ZipFile(io.BytesIO(b))
            names = z.namelist(); rep.append(f"  zip {len(b)} bytes, {len(names)} files"); rep.extend("   " + n for n in names[:200])
            pdf = next(n for n in names if re.search(r"Chap_?94|Ch\.? ?94", n))
            pathlib.Path("/tmp/c.pdf").write_bytes(z.read(pdf))
            t = subprocess.run(["pdftotext", "-layout", "/tmp/c.pdf", "-"], capture_output=True, text=True).stdout
            (out / "lk94.txt").write_text(t[:30000])
        except Exception:
            rep.append(traceback.format_exc()[-800:])
        break
# India
for u in ["https://www.cbic.gov.in/entities/view-sharepoint-doc?Path=", "https://www.cbic.gov.in/", "https://old.cbic.gov.in/htdocs-cbec/customs/cst2526-300625/cst-idx"]:
    try:
        b = get(u, 60); rep.append(f"== {u} ok {len(b)}")
    except Exception as e:
        rep.append(f"!! {u}: {e!r}")
    try:
        ctx = ssl.create_default_context(); 
        import socket
        s = ctx.wrap_socket(socket.socket(), server_hostname="www.cbic.gov.in"); s.settimeout(20)
    except Exception: pass
(out / "p19.txt").write_text("\n".join(rep), encoding="utf-8")

"""Probe 34: EAC CET Feb-25 version: schedule 2 layout and sensitive items."""
import re, urllib.request, pathlib, subprocess
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
for name in ["cet-2022-version-feb-25.pdf", "CET-2022-version-June-23--050724.pdf"]:
    r = urllib.request.urlopen(urllib.request.Request("https://www.kra.go.ke/images/publications/" + name, headers=UA), timeout=600)
    b = r.read(); rep.append(f"{name}: {len(b)} last-modified={r.headers.get('Last-Modified')}")
    pathlib.Path("/tmp/e.pdf").write_bytes(b)
    t = subprocess.run(["pdftotext", "-layout", "/tmp/e.pdf", "-"], capture_output=True, text=True).stdout
    rep.append(f"  chars {len(t)} codes {len(re.findall(r'(?m)^\\s*\\d{4}\\.\\d{2}\\.\\d{2}\\s', t))}")
    if "feb" in name:
        for k in ["SCHEDULE 2", "SCHEDULE TWO", "Sensitive", "1006.30.00", "1701.99.", "6309.00.00", "9403.30.00"]:
            for m in list(re.finditer(re.escape(k), t))[:3]:
                rep.append(f"--- {k} @{m.start()}\n" + t[max(0, m.start()-600):m.start()+900])
(out / "p34.txt").write_text("\n".join(rep))

"""Probe 5: TARIC daily publication download mechanism and zip contents."""
import io, re, urllib.request, zipfile, pathlib
import pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"}
rep = []
base = "https://ec.europa.eu/taxation_customs/dds2/taric/"
t = urllib.request.urlopen(urllib.request.Request(base + "daily_publications.jsp?Lang=en", headers=UA), timeout=120).read().decode("utf-8", "replace")
name = re.findall(r"TARIC_\d{8}_\d{4}\.zip", t)[0]
i = t.find(name)
rep.append(t[i - 1500:i + 800])
rep.append("FORMS: " + " || ".join(re.findall(r"<form[^>]*>", t)))
for cand in re.findall(r'(?:href|action|value)="([^"]*(?:download|publication|zip)[^"]*)"', t)[:20]:
    rep.append("CAND " + cand)
pathlib.Path("probe").mkdir(exist_ok=True)
pathlib.Path("probe/eu2.txt").write_text("\n".join(rep), encoding="utf-8")

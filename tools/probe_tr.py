"""Probe 37: Ghana GRA read_hs API."""
import urllib.request, pathlib, json
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36", "Referer": "https://gra.gov.gh/customs/hs_code/"}
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
rep = []
for kw in ["9403", "94", "", "furniture"]:
    try:
        b = urllib.request.urlopen(urllib.request.Request("https://gra.gov.gh/gra_user_panel/api/read_hs.php?keyWord=" + kw, headers=UA), timeout=180).read()
        rep.append(f"== '{kw}' {len(b)} bytes: {b[:1500]!r}")
        try:
            d = json.loads(b); 
            rows = d if isinstance(d, list) else (d.get("data") or d.get("records") or d.get("body") or [])
            rep.append(f"   type {type(d).__name__} rows {len(rows)} keys {list(rows[0].keys()) if rows and isinstance(rows[0], dict) else ''}")
        except Exception as e:
            rep.append(f"   not json {e!r}")
    except Exception as e:
        rep.append(f"!! '{kw}' {e!r}")
(out / "p37.txt").write_text("\n".join(rep))

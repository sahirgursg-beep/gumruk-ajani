"""IFTA fuel tax rates from New York State's published IFTA-105 rate sheet (HTML edition).

New York, as an IFTA member jurisdiction, publishes the final quarterly rates for every member
jurisdiction at tax.ny.gov. We read that page, not iftach.org (whose terms forbid republishing).

  python pipelines/ny_ifta.py data/ifta        fetch every published quarter not yet saved
Writes data/ifta/YYYY-Qn.json.
"""
import json, re, sys, urllib.request
from datetime import date
from html import unescape
from pathlib import Path

BASE = "https://www.tax.ny.gov/forms/html-instructions/{y}/motor/ifta105-{m}{yy}.htm"
FUELS = ["D", "G", "E", "P", "C", "J"]  # diesel, gasoline, ethanol, propane, CNG, biodiesel (column order on IFTA-105)
UA = "Mozilla/5.0 (compatible; LoadAndDutyBot/1.0; +https://loadandduty.com/about/)"


def num(s):
    s = s.strip().replace("$", "")
    if s in ("", "N/A", "N/C", "—", "-"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse(html):
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    title = unescape(t.group(1)).strip() if t else ""
    m = re.search(r"\((\d)(?:st|nd|rd|th) Quarter (\d{4}),\s*([^)]+)\)", title)
    if not m:
        raise ValueError(f"unexpected title: {title!r}")
    q, y, period = int(m.group(1)), int(m.group(2)), m.group(3).strip()
    body = html[html.find("<tbody"):html.find("</tbody>")]
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S):
        cells = [unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if len(cells) < 1 + 4 * len(FUELS):
            continue
        name = cells[0]
        jm = re.search(r"\(([A-Z]{2})\W*\)", name)
        if not jm:
            continue
        r = {"j": jm.group(1), "name": re.sub(r"\s*\*?\s*\(.*$", "", name).strip(), "sur": "*" in name}
        effs = []
        for i, f in enumerate(FUELS):
            eff, code, gal, lit = cells[1 + 4 * i: 5 + 4 * i]
            r[f] = [code or None, num(gal), num(lit)]
            if eff:
                effs.append(f"{f}: {eff}")
        if effs:
            r["eff"] = "; ".join(effs)
        rows.append(r)
    return {"quarter": f"{y}-Q{q}", "year": y, "q": q, "period": f"{period}, {y}", "rows": rows}


def validate(d):
    base = [r for r in d["rows"] if not r["sur"]]
    diesel = [r["D"][1] for r in base if r["D"][1] is not None]
    if len(base) < 55:
        raise ValueError(f"only {len(base)} jurisdictions")
    if len(diesel) < 55 or not all(0 <= x < 2 for x in diesel):
        raise ValueError("diesel rates missing or implausible")
    for must in ("CA", "TX", "NY", "ON", "AB"):
        if must not in {r["j"] for r in base}:
            raise ValueError(f"{must} missing")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def quarters(today=None, back=6):
    t = today or date.today()
    y, q = t.year, (t.month - 1) // 3 + 1
    out = []
    for _ in range(back):
        out.append((y, q))
        y, q = (y, q - 1) if q > 1 else (y - 1, 4)
    return out


def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    new = 0
    for y, q in quarters():
        f = out / f"{y}-Q{q}.json"
        if f.exists() and (y, q) != quarters()[0]:
            continue
        url = BASE.format(y=y, m=q * 3, yy=str(y)[2:])
        html = get(url)
        if html is None:
            print(f"{y}-Q{q}: not published yet")
            continue
        d = parse(html)
        if d["quarter"] != f"{y}-Q{q}":
            raise ValueError(f"{url} is {d['quarter']}")
        validate(d)
        d["source"] = url
        txt = json.dumps(d, indent=0, ensure_ascii=False)
        if not f.exists() or f.read_text() != txt:
            f.write_text(txt); new += 1
        print(f"{y}-Q{q}: {len(d['rows'])} rows")
    print(f"updated {new}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/ifta")

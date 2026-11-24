#!/usr/bin/env python3
"""Weekly retail on-highway diesel prices from the U.S. Energy Information Administration (EIA).

Source: EIA Petroleum & Other Liquids, "Weekly Retail Gasoline and Diesel Prices", No. 2 diesel retail prices
(dollars per gallon, including taxes), one history page per region. Published Mondays, released on Tuesdays.

Writes data/diesel/:
  weekly.csv   date, region, price  (all weeks EIA publishes, newest last)
  state.json   latest date, latest price per region, updated_at
Refuses (exit non-zero, writes nothing) if a page's layout changes, the US series is stale, or prices look wrong.
"""
import csv, json, os, re, sys, time, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

OUT = Path(os.environ.get("DIESEL_DIR", Path(__file__).resolve().parent.parent / "data" / "diesel"))
URL = "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=EMD_EPD2D_PTE_{}_DPG&f=W"
UA = "LoadAndDuty data pipeline (+https://loadandduty.com)"
REGIONS = {  # EIA series code -> (slug, name)
    "NUS": ("us", "U.S. average"),
    "R10": ("east-coast", "East Coast (PADD 1)"),
    "R1X": ("new-england", "New England (PADD 1A)"),
    "R1Y": ("central-atlantic", "Central Atlantic (PADD 1B)"),
    "R1Z": ("lower-atlantic", "Lower Atlantic (PADD 1C)"),
    "R20": ("midwest", "Midwest (PADD 2)"),
    "R30": ("gulf-coast", "Gulf Coast (PADD 3)"),
    "R40": ("rocky-mountain", "Rocky Mountain (PADD 4)"),
    "R50": ("west-coast", "West Coast (PADD 5)"),
    "SCA": ("california", "California"),
    "R5XCA": ("west-coast-less-california", "West Coast less California"),
}
MONTHS = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("latin-1")


def parse(html):
    """[(date, price)] from an EIA weekly history page. Rows are 'YYYY-Mon' followed by (mm/dd, value) pairs."""
    out = []
    for row in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"<[^>]+>|&nbsp;", " ", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if not cells:
            continue
        m = re.fullmatch(r"(\d{4})-([A-Z][a-z]{2})", cells[0])
        if not m or m.group(2) not in MONTHS:
            continue
        year, month = int(m.group(1)), MONTHS[m.group(2)]
        for md, val in zip(cells[1::2], cells[2::2]):
            md, val = md.strip(), val.strip()
            if not md or not val:
                continue
            mm, dd = (int(x) for x in md.split("/"))
            y = year + 1 if (month == 12 and mm == 1) else year  # a week label can roll into January
            out.append((date(y, mm, dd), float(val)))
    return out


def validate(series):
    us = series.get("us")
    if not us or len(us) < 500:
        raise SystemExit(f"US series has {len(us) if us else 0} weeks; the page layout may have changed.")
    latest = us[-1][0]
    if latest < date.today() - timedelta(days=21):
        raise SystemExit(f"Latest US week is {latest}, more than three weeks old.")
    for slug, rows in series.items():
        bad = [p for _, p in rows[-60:] if not 0.5 < p < 15]
        if bad:
            raise SystemExit(f"{slug}: implausible prices {bad[:3]}.")
        if rows[-1][0] < latest - timedelta(days=14):
            raise SystemExit(f"{slug}: latest week {rows[-1][0]} lags the US series ({latest}).")


def main():
    series = {}
    for code, (slug, _) in REGIONS.items():
        rows = parse(fetch(URL.format(code)))
        rows.sort()
        series[slug] = rows
        print(f"{slug}: {len(rows)} weeks, latest {rows[-1] if rows else None}")
        time.sleep(1)
    validate(series)
    prev = json.loads((OUT / "state.json").read_text()) if (OUT / "state.json").exists() else {}
    latest = series["us"][-1][0].isoformat()
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "weekly.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "region", "price"])
        for slug, rows in series.items():
            for d, p in rows:
                w.writerow([d.isoformat(), slug, f"{p:.3f}"])
    state = {"latest": latest, "source": "U.S. Energy Information Administration, Weekly Retail On-Highway Diesel Prices",
             "regions": {slug: {"name": REGIONS[c][1], "date": series[slug][-1][0].isoformat(), "price": series[slug][-1][1]}
                         for c, (slug, _) in REGIONS.items()},
             "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (OUT / "state.json").write_text(json.dumps(state, indent=1) + "\n")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write(f"Latest week {latest} (previous {prev.get('latest')}): US ${series['us'][-1][1]:.3f}/gal\n")


if __name__ == "__main__":
    main()

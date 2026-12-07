"""UK import duty for the same goods, shown on each U.S. HTS heading page.

Data: data/uk-tariff/headings.json from pipelines/uk_tariff.py (UK Trade Tariff API, Open Government Licence v3.0).
Codes are compared at the 6-digit Harmonized System level, the last level the two schedules share.
"""
import json
from html import escape as e
from pathlib import Path

MAX_LINES = 60


def load(data_dir):
    f = Path(data_dir) / "uk-tariff" / "headings.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def _pct(s):
    """'20.00 %' -> '20%', '0.00 %' -> 'Free'; anything else (specific duties) as published."""
    s = (s or "").strip()
    if s.endswith("%"):
        try:
            v = float(s.rstrip("%").strip())
        except ValueError:
            return s
        return "Free" if v == 0 else f"{v:g}%"
    return s or "–"


def us_rates_by_hs6(rows):
    """{'950300': ['Free'], ...} from the U.S. heading rows (code, indent, desc, general, ...)."""
    out = {}
    for r in rows:
        digits = r[0].replace(".", "")
        if len(digits) >= 8 and r[3]:
            out.setdefault(digits[:6], [])
            if r[3] not in out[digits[:6]]:
                out[digits[:6]].append(r[3])
    return out


def section(heading, rows, uk):
    if not uk:
        return ""
    h = uk.get("headings", {}).get(heading)
    if not h or not h.get("lines"):
        return ""
    us = us_rates_by_hs6(rows)
    lines = h["lines"]
    shown = lines[:MAX_LINES]
    trs = ""
    last6 = None
    for l in shown:
        hs6 = l["code"][:6]
        first = hs6 != last6
        last6 = hs6
        us_rate = ", ".join(us.get(hs6, [])) or "–"
        code = f'{l["code"][:4]}.{l["code"][4:6]}.{l["code"][6:8]}.{l["code"][8:]}'
        vat = " or ".join(_pct(v) for v in l.get("vat", [])) or "–"
        trs += (f'<tr{" class=g" if first else ""}><td class="c">{hs6[:4]}.{hs6[4:]}</td><td class="c">{code}</td><td>{e(l["desc"])}</td>'
                f'<td class="r">{e(_pct(l["duty"]))}</td><td class="r">{e(vat)}</td><td class="r">{e(us_rate) if first else ""}</td></tr>')
    more = len(lines) - len(shown)
    link = f"https://www.trade-tariff.service.gov.uk/headings/{heading}"
    more_txt = f' {more} more lines are on the <a href="{link}" rel="nofollow">UK Trade Tariff</a>.' if more > 0 else ""
    return f"""<section style="padding-top:0"><div class="wrap">
<h2>UK import duty for heading {heading}</h2>
<p>The same goods entering the United Kingdom. The two tariffs share the first 6 digits (the Harmonized System subheading); the digits after that are national, so compare lines by subheading. The UK rate shown is the non-preferential duty that applies when no trade agreement covers the goods, which is the case for most goods made in the United States.</p>
<div class="tablewrap"><table class="hts uk"><thead><tr><th>Subheading</th><th>UK code</th><th>Description</th><th>UK duty</th><th>UK VAT</th><th>U.S. general rate</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note" style="margin-top:8px">Goods from a country with a UK trade agreement (for example the EU, Japan, Canada or Australia) can pay less with proof of origin, and some goods face quotas, anti-dumping duties or licences.{more_txt} Source: <a href="{link}" rel="nofollow">UK Trade Tariff</a>, HM Revenue &amp; Customs and the Department for Business and Trade, data as of {e(uk.get("fetched", ""))}. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/" rel="nofollow">Open Government Licence v3.0</a>.</p>
</div></section>"""

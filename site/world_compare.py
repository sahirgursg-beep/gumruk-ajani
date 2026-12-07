"""Import duty for the same goods in several markets, by HS subheading, on each U.S. HTS heading page.

Data (all re-shaped from official sources by the pipelines in this repo):
  UK  data/uk-tariff  UK Trade Tariff API (OGL v3), non-preferential duty
  EU  data/eu-tariff  EU Common Customs Tariff third-country duty, via the UK XI service (OGL v3)
  CA  data/ca-tariff  CBSA Customs Tariff, MFN rate
  TR  data/tr-tariff  Ticaret Bakanlığı: İthalat Rejimi Kararı "Diğer Ülkeler" duty and İGV
Codes are compared at the 6-digit Harmonized System level, the last level all schedules share.
When lines inside one subheading have different rates, the range is shown.
"""
import json
import re
from html import escape as e
from pathlib import Path

SHORT = {"uk": "UK", "eu": "EU", "ca": "CA", "jp": "JP", "kr": "KR", "cn": "CN", "vn": "VN", "mx": "MX", "tr": "TR"}
MARKETS = [("uk", "United Kingdom"), ("eu", "European Union"), ("ca", "Canada"), ("jp", "Japan"), ("kr", "South Korea"), ("cn", "China"), ("vn", "Vietnam"), ("mx", "Mexico"), ("tr", "Türkiye")]


def load(data_dir):
    out = {}
    for key, _ in MARKETS:
        f = Path(data_dir) / f"{key}-tariff" / "headings.json"
        if f.exists():
            out[key] = json.loads(f.read_text(encoding="utf-8"))
    return out


def _norm(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    m = re.fullmatch(r"(\d+(?:\.\d+)?) ?%", s)
    if m:
        v = float(m.group(1))
        return "Free" if v == 0 else f"{v:g}%"
    return "Free" if s.lower() == "free" else s


def summarize(values):
    """Distinct rates in a subheading -> one short cell."""
    vals = []
    for v in values:
        v = _norm(v)
        if v and v not in vals:
            vals.append(v)
    if not vals:
        return "–"
    if len(vals) <= 2:
        return " / ".join(vals)
    nums = [0.0 if v == "Free" else float(v[:-1]) for v in vals if v == "Free" or re.fullmatch(r"\d+(?:\.\d+)?%", v)]
    if len(nums) == len(vals):
        lo, hi = min(nums), max(nums)
        return f"{'Free' if lo == 0 else f'{lo:g}%'} to {hi:g}%"
    return "varies by line"


def _tr_rate(line):
    du = line.get("du")
    if du is None:
        return ""
    s = "Free" if du == 0 else (f"{du:g}%" if isinstance(du, (int, float)) else str(du))
    igv = [g["du"] for g in line.get("igv", []) if isinstance(g.get("du"), (int, float)) and g["du"] > 0]
    if igv:
        s += f" + {max(igv):g}% add."
    return s


def by_hs6(key, doc, heading):
    h = (doc or {}).get("headings", {}).get(heading)
    if not h:
        return {}
    out = {}
    for ln in h.get("lines", []):
        digits = re.sub(r"\D", "", ln["code"])
        if key == "tr":
            r = _tr_rate(ln)
        elif key == "ca":
            r = ln.get("mfn", "")
        elif key in ("cn", "vn", "mx", "kr"):
            r = ln.get("duty", "")
            r = f"{r}%" if re.fullmatch(r"\d+(?:\.\d+)?", r or "") else r
            if key == "mx" and not r:
                r = "Prohibited" if (ln.get("igi") or "").startswith("Prohib") else ln.get("igi", "")
        else:
            r = ln.get("duty", "")
        out.setdefault(digits[:6], []).append(r)
    return {k: summarize(v) for k, v in out.items()}


def _cell(v):
    """Rates stay on one line each; a cell may break only between them."""
    return "&nbsp;/ ".join(f'<span class="nw">{e(x)}</span>' for x in str(v).split(" / "))


def section(heading, us_by_hs6, docs):
    """us_by_hs6: {'940360': ['Free']} from uk_compare.us_rates_by_hs6."""
    present = [(k, n) for k, n in MARKETS if k in docs]
    cols = {k: by_hs6(k, docs[k], heading) for k, _ in present}
    if sum(1 for c in cols.values() if c) < 2:
        return ""
    subs = sorted(set(us_by_hs6) | {h for c in cols.values() for h in c})
    if not subs:
        return ""
    head = "".join(f'<th><span class="lg">{e(n)}</span><abbr class="sm" title="{e(n)}">{SHORT[k]}</abbr></th>' for k, n in present)
    trs = ""
    for s in subs:
        cells = "".join(f'<td class="r">{_cell(cols[k].get(s, "–"))}</td>' for k, _ in present)
        trs += f'<tr><td class="c">{s[:4]}.{s[4:]}</td><td class="r">{_cell(summarize(us_by_hs6.get(s, [])))}</td>{cells}</tr>'
    dates = " · ".join(f"{n} {e(docs[k].get('fetched', ''))}" for k, n in present)
    return f"""<section style="padding-top:0"><div class="wrap">
<h2>Import duty for heading {heading} in {len(present) + 1} markets</h2>
<p>The normal (non-preferential) duty on the same goods in the United States and {len(present)} other markets, side by side for each 6-digit subheading. Where the lines in a subheading have different rates, the range is shown.</p>
<div class="tablewrap"><table class="hts wc"><thead><tr><th>Subheading</th><th><span class="lg">United States</span><abbr class="sm" title="United States">US</abbr></th>{head}</tr></thead><tbody>{trs}</tbody></table></div>
<p class="note" style="margin-top:8px">United States: HTS general rate. United Kingdom: UK Global Tariff. European Union: Common Customs Tariff third-country duty; U.S.-origin goods in chapters 25 to 97 enter the EU duty-free from July 1, 2026 (<a href="/guides/export-us-goods-to-eu-zero-tariff/">details</a>). Canada: MFN tariff. Japan: rate for WTO members (WTO, temporary or general rate as applied). South Korea: lower of the basic and WTO rates. China: MFN or provisional rate, before additional tariffs on U.S. goods. Vietnam: preferential (MFN) import duty. Mexico: general import duty (IGI) for origins without a trade agreement. Türkiye: duty for “other countries” under the Import Regime Decree, plus the additional customs duty (İGV) where it applies. Trade agreements, preference programs, anti-dumping duties, Section 232/301 duties, surtaxes (such as <a href="/guides/canada-counter-tariffs-us-goods/">Canada’s counter-tariffs on U.S. goods</a>) and VAT are not included. Data as of: {dates}. Sources: USITC; UK Trade Tariff (OGL v3.0); CBSA; Japan Customs; Korea Customs Service (KOGL Type 1); Customs Tariff Commission of the State Council (China); Vietnam Customs (compiled tariff); LIGIE, Cámara de Diputados (Mexico); T.C. Ticaret Bakanlığı.</p>
</div></section>"""

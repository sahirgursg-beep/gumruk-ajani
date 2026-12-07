"""Product pages: /hts-code/ and /hts-code/<slug>/.

One page per product in products_data.PRODUCTS: the usual HS subheading, the facts that decide it, the U.S. 10-digit
lines with their general rate, the duty for the same subheading in 15 markets, and the neighbouring subheadings
for a product that does not quite match. Heading pages (/hts/<heading>/) link back to the products filed under them.
"""
import json
import re
from html import escape as e
from pathlib import Path
from urllib.parse import quote

import hts as hts_mod
import world_compare
from products_data import PRODUCTS

MARKETS = [("eu", "European Union"), ("uk", "United Kingdom"), ("ca", "Canada"), ("mx", "Mexico"), ("br", "Brazil"),
           ("jp", "Japan"), ("kr", "South Korea"), ("cn", "China"), ("vn", "Vietnam"), ("tr", "Türkiye"),
           ("gcc", "Gulf states (GCC)"), ("za", "South Africa (SACU)"), ("nz", "New Zealand"), ("no", "Norway"),
           ("lk", "Sri Lanka"), ("ch", "Switzerland"), ("ua", "Ukraine"), ("eac", "East African Community"), ("my", "Malaysia")]
PCT = {"kr", "cn", "vn", "mx", "br", "gcc"}


def load(data_dir):
    out = {}
    for k, _ in MARKETS:
        f = Path(data_dir) / f"{k}-tariff" / "headings.json"
        if f.exists():
            out[k] = json.loads(f.read_text(encoding="utf-8"))
    return out


def _rate(k, ln):
    if k == "tr":
        return world_compare._tr_rate(ln)
    if k == "ca":
        return ln.get("mfn", "")
    if k in ("za", "lk"):
        g = ln.get("general", "")
        return "Free" if g.lower() == "free" else g
    if k == "ua":
        return re.sub(r"\s+%", "%", ln.get("mfn", ""))
    if k in ("no", "ch", "eac", "my"):
        return ln.get("rate", "")
    r = ln.get("duty", "")
    return f"{r}%" if k in PCT and re.fullmatch(r"\d+(?:\.\d+)?", str(r or "")) else r


def market_rates(docs, hs6):
    rows = []
    for k, name in MARKETS:
        h = (docs.get(k) or {}).get("headings", {}).get(hs6[:4])
        vals = [_rate(k, ln) for ln in (h or {}).get("lines", []) if re.sub(r"\D", "", ln["code"]).startswith(hs6)]
        if vals:
            rows.append((name, world_compare.summarize(vals), len(vals)))
    return rows


def us_lines(chapters, hs6):
    rows = chapters.get(hs6[:2], [])
    six, lines = "", []
    for r in rows:
        d = r[0].replace(".", "")
        if d == hs6:
            six = r[2]
        if d.startswith(hs6) and len(d) == 10:
            lines.append((r[0], r[2], r[3] or (r[8] if len(r) > 8 else "") or ""))
    return six, lines


def siblings(chapters, hs6):
    out = []
    for r in chapters.get(hs6[:2], []):
        d = r[0].replace(".", "")
        if len(d) == 6 and d[:4] == hs6[:4] and d != hs6:
            out.append((d, r[2]))
    return out


def build(pages, page, intro, src, data_dir):
    meta, chapters = hts_mod.load(src)
    if not meta:
        return 0
    docs = load(data_dir)
    idx = "/hts-code/"
    crumbs = [("/", "LoadAndDuty"), (idx, "HTS codes by product")]
    made, by_heading = [], {}
    for slug, name, hs6, decides in PRODUCTS:
        six, lines = us_lines(chapters, hs6)
        if not lines and not six:
            continue
        code = f"{hs6[:4]}.{hs6[4:]}"
        u = f"{idx}{slug}/"
        first = lines[0][0] if lines else code
        rates = market_rates(docs, hs6)
        us_rates = world_compare.summarize([g for _, _, g in lines]) if lines else "–"
        trs_us = "".join(f'<tr><td class="c"><a href="/hts/{hs6[:4]}/#h{c.replace(".", "")}">{e(c)}</a></td><td>{e(d)}</td><td class="r">{e(g or "–")}</td></tr>' for c, d, g in lines)
        trs_w = "".join(f'<tr><td>{e(n)}</td><td class="r">{e(r)}</td></tr>' for n, r, _ in rates)
        sib = "".join(f'<li><a href="/hts/{hs6[:4]}/#h{d}"><b>{d[:4]}.{d[4:]}</b></a> {e(t)}</li>' for d, t in siblings(chapters, hs6))
        label = name if name[:3].isupper() else name[0].lower() + name[1:]
        body = intro(f"HTS code for {label}",
                     f"{e(name)} is usually classified under HS subheading <b>{code}</b>"
                     f"{': ' + e(six.rstrip(':')) if six else ''}. U.S. general duty: <b>{e(us_rates)}</b>.", crumbs + [(u, name)])
        body += f"""<section><div class="wrap prose">
<h2>What decides the code</h2><p>{e(decides)}</p>
<h2>U.S. HTS lines for {code}</h2>
<div class="tablewrap"><table class="hts"><thead><tr><th>HTS code</th><th>Description</th><th>General rate</th></tr></thead><tbody>{trs_us}</tbody></table></div>
<p><a class="btn" href="/import-duty-calculator/?code={e(first.replace('.', ''))}">Calculate U.S. duty for {e(first)}</a></p>
<h2>Import duty for {code} in other markets</h2>
<div class="tablewrap"><table class="hts wc"><thead><tr><th>Market</th><th>General duty</th></tr></thead><tbody>{trs_w}</tbody></table></div>
<p class="note">General (non-preferential) duty for goods from countries without a trade agreement, before VAT and other taxes. Where the national lines under {code} carry different rates, the range is shown. Sources and dates are on each market's <a href="/tariff-changes/">feed status</a>.</p>
{"<h2>Not quite your product?</h2><p>Other subheadings of heading " + hs6[:4] + ":</p><ul>" + sib + "</ul>" if sib else ""}
<h2>Check before you declare</h2>
<p>This is the usual classification for the product described. Material, function, how the goods are put up and the exact tariff notes can move a product to another code; your customs broker makes the final classification. See how U.S. Customs classified similar goods in <a href="https://rulings.cbp.gov/search?term={quote(name)}&amp;collection=ALL&amp;sortBy=RELEVANCE&amp;pageSize=30&amp;page=1" rel="noopener">CBP rulings (CROSS)</a>, or browse <a href="/hts/{hs6[:4]}/">all lines of heading {hs6[:4]}</a>.</p>
</div></section>"""
        title = f"HTS Code for {name}: {code} and Import Duty | LoadAndDuty"
        desc = f"{name}: HS {code}, U.S. general duty {us_rates}, the 10-digit HTS lines and the import duty in {len(rates) + 1} markets."
        pages[u] = page(u, title, desc, body, idx)
        made.append((slug, name, code))
        by_heading.setdefault(hs6[:4], []).append((u, name, code))
    lis = "".join(f'<li><a href="{idx}{s}/">{e(n)}</a> <span class="note">{e(c)}</span></li>' for s, n, c in sorted(made, key=lambda x: x[1]))
    body = intro("HTS codes by product", f"The usual HS subheading and import duty for {len(made)} commonly traded products, each checked against the tariff text.", crumbs)
    body += f'<section><div class="wrap prose"><ul class="hl">{lis}</ul><p><a href="/hts/popular-imports/">HTS headings for common imports</a> · <a href="/hts-code-lookup/">Search the HTS</a></p></div></section>'
    pages[idx] = page(idx, "HTS Codes by Product: classification and import duty | LoadAndDuty",
                      f"Find the HTS code and import duty for {len(made)} common products, from laptops and solar panels to furniture, clothing and food.", body, idx)
    for h4, items in by_heading.items():
        hp = f"/hts/{h4}/"
        if hp in pages:
            block = ('<section style="padding-top:0"><div class="wrap"><h2>Products usually classified here</h2><ul class="hl">'
                     + "".join(f'<li><a href="{u}">{e(n)}</a> <span class="note">{e(c)}</span></li>' for u, n, c in items) + "</ul></div></section>")
            pages[hp] = pages[hp].replace("</main>", block + "\n</main>", 1)
    return len(made)

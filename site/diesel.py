"""Diesel price pages and the fuel surcharge calculator, built from data/diesel (EIA weekly retail on-highway diesel)."""
import csv, json
from collections import defaultdict
from datetime import date
from html import escape as e

SOURCE = "https://www.eia.gov/petroleum/gasdiesel/"
ORDER = ["us", "east-coast", "new-england", "central-atlantic", "lower-atlantic", "midwest", "gulf-coast", "rocky-mountain", "west-coast", "california",
         "west-coast-less-california"]


def load(data_dir):
    p = data_dir / "diesel"
    if not (p / "state.json").exists():
        return None, None
    state = json.loads((p / "state.json").read_text())
    series = defaultdict(list)
    for r in csv.DictReader((p / "weekly.csv").open(encoding="utf-8")):
        series[r["region"]].append((r["date"], float(r["price"])))
    for k in series:
        series[k].sort()
    return state, series


def h(d):
    return date.fromisoformat(d).strftime("%B %-d, %Y")


def chg(a, b):
    if b is None:
        return "–"
    d = a - b
    cls = "up" if d > 0.0005 else "down" if d < -0.0005 else ""
    return f'<span class="{cls}">{"+" if d > 0 else "−" if d < 0 else ""}${abs(d):.3f}</span>'


def ago(rows, weeks):
    return rows[-1 - weeks][1] if len(rows) > weeks else None


def svg_chart(rows, w=720, ht=220):
    pts = rows[-104:]
    lo, hi = min(p for _, p in pts), max(p for _, p in pts)
    pad = (hi - lo) * 0.12 or 0.1
    lo, hi = lo - pad, hi + pad
    x = lambda i: 46 + i * (w - 60) / max(1, len(pts) - 1)
    y = lambda v: 12 + (hi - v) * (ht - 40) / (hi - lo)
    path = "M" + " L".join(f"{x(i):.1f} {y(v):.1f}" for i, (_, v) in enumerate(pts))
    ticks = [lo + pad + k * (hi - lo - 2 * pad) / 3 for k in range(4)]
    grid = "".join(f'<line x1="46" x2="{w - 14}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#DCDDE2"/><text x="40" y="{y(t) + 4:.1f}" text-anchor="end">${t:.2f}</text>' for t in ticks)
    anchor = {0: "start", len(pts) // 2: "middle", len(pts) - 1: "end"}
    lab = "".join(f'<text x="{x(i):.1f}" y="{ht - 6}" text-anchor="{anchor[i]}">{date.fromisoformat(d).strftime("%b %Y")}</text>'
                  for i, (d, _) in enumerate(pts) if i in anchor)
    last = pts[-1]
    return (f'<div class="chartbox"><svg viewBox="0 0 {w} {ht}" role="img" aria-label="Diesel price, last two years">{grid}{lab}'
            f'<path d="{path}" fill="none" stroke="#FF5236" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<circle cx="{x(len(pts) - 1):.1f}" cy="{y(last[1]):.1f}" r="5" fill="#FFA514"/></svg></div>')


def calculator(state, url):
    regs = state["regions"]
    opts = "".join(f'<option value="{k}" data-p="{regs[k]["price"]:.3f}">{e(regs[k]["name"])}: ${regs[k]["price"]:.3f}</option>' for k in ORDER if k in regs)
    f = lambda n, l, v="", s="": f'<label class="f">{l}<input name="{n}" inputmode="decimal" autocomplete="off" value="{v}"{s}></label>'
    return f"""<div class="calc">
<form class="panel" id="fs" novalidate><h2>Fuel price</h2>
<label class="f">This week’s EIA price<select name="reg">{opts}</select></label>
<div class="row r3" style="margin-top:10px">{f("cur", "Current price ($/gal)", f'{regs["us"]["price"]:.3f}')}{f("base", "Base price ($/gal)", "1.25")}{f("mpg", "Miles per gallon", "6.5")}</div>
<h2 style="margin-top:20px">Trip (optional)</h2>
<div class="row r3">{f("mi", "Miles")}{f("rate", "Linehaul rate ($/mile)")}{f("flat", "Or linehaul total ($)")}</div>
<p class="note" style="margin-top:12px">The base price and miles per gallon are set in your contract or the carrier’s tariff. $1.25 and 6.5 mpg are only starting values.</p></form>
<aside class="result" aria-live="polite"><div class="k">Fuel surcharge per mile</div><div class="v" id="pm">–</div><div class="bar"></div>
<dl><dt>Per trip</dt><dd id="pt">–</dd><dt>Share of linehaul</dt><dd id="pc">–</dd><dt>Price above base</dt><dd id="gap">–</dd></dl>
<p class="msg" id="msg">Price week of {h(state["latest"])}, from the U.S. Energy Information Administration.</p></aside></div>
<script>(function(){{var F=document.getElementById('fs');function v(n){{var x=String(F.elements[n].value||'').replace(/[$,]/g,'').trim();return x===''?null:parseFloat(x);}}var $=function(i){{return document.getElementById(i);}};
F.elements.reg.addEventListener('change',function(){{F.elements.cur.value=F.elements.reg.selectedOptions[0].dataset.p;go();}});
function go(){{var c=v('cur'),b=v('base'),m=v('mpg'),mi=v('mi'),r=v('rate'),fl=v('flat');
if([c,b,m].some(function(x){{return x===null||isNaN(x);}})||m<=0){{['pm','pt','pc','gap'].forEach(function(i){{$(i).textContent='–';}});return;}}
var pm=Math.max(0,(c-b)/m);$('pm').innerHTML='$'+pm.toFixed(3)+'<small>/mile</small>';$('gap').textContent='$'+(c-b).toFixed(3)+'/gal';
$('pt').textContent=mi?'$'+(pm*mi).toLocaleString('en-US',{{minimumFractionDigits:2,maximumFractionDigits:2}}):'–';
var lh=fl||(r&&mi?r*mi:null),per=r||(fl&&mi?fl/mi:null);$('pc').textContent=per?(pm/per*100).toFixed(1)+'%':'–';}}
F.addEventListener('input',go);go();}})();</script>"""


def build(pages, page, intro, others, data_dir, checked):
    state, series = load(data_dir)
    if not state:
        return None
    us = series["us"]
    latest = state["latest"]
    regs = state["regions"]

    # ---- fuel surcharge calculator
    url = "/fuel-surcharge-calculator/"
    body = intro("Fuel surcharge calculator",
                 f"Work out a per-mile fuel surcharge from this week’s diesel price. The U.S. average was <b>${us[-1][1]:.3f}</b> a gallon in the week of {h(latest)}.",
                 [("/", "LoadAndDuty"), (url, "Fuel surcharge calculator")])
    body += f"""<section><div class="wrap">{calculator(state, url)}</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How a per-mile fuel surcharge works</h2>
<p>Most truckload contracts use the same formula: take the week’s diesel price, subtract the base price agreed in the contract, and divide by the miles per gallon the contract assumes.</p>
<p><b>Fuel surcharge per mile = (current diesel price − base price) ÷ miles per gallon</b></p>
<p>Example: with diesel at $4.00, a base of $1.25 and 6.5 mpg, the surcharge is ($4.00 − $1.25) ÷ 6.5 = $0.423 a mile. On a 1,000-mile load that adds $423.</p>
<p>The price used is normally the U.S. Department of Energy (EIA) weekly retail on-highway diesel average, published on Mondays and released on Tuesdays, either the national average or the region where the load starts.</p>
<h2>LTL and parcel surcharges are different</h2>
<p>Less-than-truckload and parcel carriers usually charge a percentage of the freight charge, read from their own table of diesel price bands. Those tables differ by carrier and change often, so use your carrier’s published table for LTL; the per-mile method here is for truckload and dedicated freight.</p>
<p class="note">Diesel prices: U.S. Energy Information Administration, Weekly Retail On-Highway Diesel Prices, updated automatically every week. Last updated for the week of {h(latest)}.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>"""
    pages[url] = page(url, f"Fuel Surcharge Calculator (diesel ${us[-1][1]:.3f}, week of {h(latest)}) | LoadAndDuty",
                      "Free trucking fuel surcharge calculator using this week's EIA diesel price by region: surcharge per mile, per trip and as a share of linehaul.", body, url)

    # ---- diesel prices: national page
    region = lambda k: e(regs[k]["name"]) if k == "us" else f'<a href="/diesel-prices/{k}/">{e(regs[k]["name"])}</a>'  # the national row is this page
    rows = "".join(f'<tr><td>{region(k)}</td><td class="num"><b>${series[k][-1][1]:.3f}</b></td>'
                   f'<td class="num">{chg(series[k][-1][1], ago(series[k], 1))}</td><td class="num">{chg(series[k][-1][1], ago(series[k], 52))}</td></tr>'
                   for k in ORDER if k in series)
    table = ('<div class="tablewrap"><table><thead><tr><th>Region</th><th class="num">Price per gallon</th><th class="num">vs last week</th>'
             f'<th class="num">vs a year ago</th></tr></thead><tbody>{rows}</tbody></table></div>')
    yr = ago(us, 52)
    body = intro(f"Diesel prices this week: ${us[-1][1]:.3f} a gallon",
                 f"U.S. average retail price of on-highway diesel for the week of <b>{h(latest)}</b>, with every region, from the Energy Information Administration.",
                 [("/", "LoadAndDuty"), ("/diesel-prices/", "Diesel prices")])
    body += f"""<section><div class="wrap grid facts">
<div class="card"><div class="k">U.S. average</div><div class="v">${us[-1][1]:.3f}</div><div class="note">per gallon, week of {h(latest)}</div></div>
<div class="card"><div class="k">Change in a week</div><div class="v">{chg(us[-1][1], ago(us, 1))}</div><div class="note">from ${ago(us, 1):.3f}</div></div>
<div class="card"><div class="k">Change in a year</div><div class="v">{chg(us[-1][1], yr)}</div><div class="note">from ${yr:.3f}</div></div>
<div class="card"><div class="k">Highest region</div><div class="v">${max(series[k][-1][1] for k in ORDER if k in series):.3f}</div><div class="note">{e(regs[max((k for k in ORDER if k in series), key=lambda k: series[k][-1][1])]["name"])}</div></div>
</div></section>
<section style="padding-top:0"><div class="wrap"><h2>By region</h2><p class="sub">Regions are the EIA’s Petroleum Administration for Defense Districts (PADDs).</p>{table}</div></section>
<section style="padding-top:0"><div class="wrap"><h2>U.S. average, last two years</h2>{svg_chart(us)}
<p style="margin-top:16px"><a class="btn" href="/fuel-surcharge-calculator/">Calculate a fuel surcharge with this week’s price</a></p>
<p class="note">Source: U.S. Energy Information Administration, <a href="{SOURCE}" rel="noopener">Gasoline and Diesel Fuel Update</a>. Prices include taxes. Updated automatically every Tuesday.</p></div></section>"""
    pages["/diesel-prices/"] = page("/diesel-prices/", f"Diesel Prices This Week: ${us[-1][1]:.3f} U.S. Average ({h(latest)}) | LoadAndDuty",
                                    f"Weekly U.S. on-highway diesel price ${us[-1][1]:.3f} for the week of {h(latest)}, with all EIA regions, weekly and yearly change and two-year chart.", body, "/diesel-prices/")

    # ---- one page per region
    for k in ORDER:
        if k == "us" or k not in series:
            continue
        s = series[k]
        n = regs[k]["name"]
        u = f"/diesel-prices/{k}/"
        recent = "".join(f'<tr><td>{h(d)}</td><td class="num">${p:.3f}</td><td class="num">{chg(p, s[-2 - i][1]) if len(s) > i + 1 else "–"}</td></tr>'
                         for i, (d, p) in enumerate(reversed(s[-26:])))
        years = defaultdict(list)
        for d, p in s:
            years[d[:4]].append(p)
        yrows = "".join(f'<tr><td>{y}</td><td class="num">${sum(v) / len(v):.3f}</td><td class="num">${min(v):.3f}</td><td class="num">${max(v):.3f}</td></tr>'
                        for y, v in sorted(years.items(), reverse=True)[:12])
        diff = s[-1][1] - us[-1][1]
        body = intro(f"Diesel prices: {n}", f"<b>${s[-1][1]:.3f}</b> a gallon in the week of {h(s[-1][0])}, "
                     f"{'above' if diff > 0 else 'below'} the U.S. average by ${abs(diff):.3f}.",
                     [("/", "LoadAndDuty"), ("/diesel-prices/", "Diesel prices"), (u, n)])
        body += f"""<section><div class="wrap grid facts">
<div class="card"><div class="k">This week</div><div class="v">${s[-1][1]:.3f}</div><div class="note">per gallon</div></div>
<div class="card"><div class="k">vs last week</div><div class="v">{chg(s[-1][1], ago(s, 1))}</div></div>
<div class="card"><div class="k">vs a year ago</div><div class="v">{chg(s[-1][1], ago(s, 52))}</div></div>
<div class="card"><div class="k">vs U.S. average</div><div class="v">{chg(s[-1][1], us[-1][1])}</div></div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Last two years</h2>{svg_chart(s)}</div></section>
<section style="padding-top:0"><div class="wrap"><div class="grid" style="align-items:start">
<div><h2>Last 26 weeks</h2><div class="tablewrap"><table><thead><tr><th>Week of</th><th class="num">Price</th><th class="num">Change</th></tr></thead><tbody>{recent}</tbody></table></div></div>
<div><h2>By year</h2><div class="tablewrap"><table><thead><tr><th>Year</th><th class="num">Average</th><th class="num">Low</th><th class="num">High</th></tr></thead><tbody>{yrows}</tbody></table></div></div>
</div>
<p style="margin-top:16px"><a class="btn" href="/fuel-surcharge-calculator/">Fuel surcharge calculator</a> <a class="btn ghost" href="/diesel-prices/">All regions</a></p>
<h2 style="margin-top:22px">Other regions</h2><p>{" · ".join(f'<a href="/diesel-prices/{x}/">{regs[x]["name"]}</a>' for x in ORDER if x not in ("us", k) and x in series)}</p>
<p><a href="/guides/fuel-surcharge-formula/">How fuel surcharges are calculated</a> · <a href="/ifta-fuel-tax-rates/">IFTA fuel tax rates by state</a></p>
<p class="note">Source: U.S. Energy Information Administration, weekly retail on-highway diesel prices including taxes. Updated automatically every Tuesday.</p></div></section>"""
        pages[u] = page(u, f"{n} Diesel Prices This Week: ${s[-1][1]:.3f} ({h(s[-1][0])}) | LoadAndDuty",
                        f"Weekly on-highway diesel price for {n}: ${s[-1][1]:.3f} in the week of {h(s[-1][0])}, change on the week and year, two-year chart and yearly averages.", body, "/diesel-prices/")
    return {"price": us[-1][1], "week": h(latest)}

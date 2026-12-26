"""IFTA fuel tax calculator and quarterly rate tables, from data/ifta/*.json (New York IFTA-105)."""
import json, re
from html import escape as e
from pathlib import Path

FUELS = {"D": "Diesel", "G": "Gasoline", "J": "Biodiesel", "P": "Propane (LPG)", "C": "Natural gas (CNG)", "E": "Ethanol"}
QN = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}
CANADA = {"AB", "BC", "MB", "NB", "NL", "NS", "ON", "PE", "QC", "SK"}


def load(data_dir):
    out = []
    for f in sorted(Path(data_dir).glob("*.json")):
        out.append(json.loads(f.read_text()))
    return out  # oldest first


def compact(d):
    """{J: [name, {fuel: [rate, surcharge]}, note]} with rates in US$ per gallon."""
    js = {}
    for r in d["rows"]:
        x = js.setdefault(r["j"], [r["name"], {}, ""])
        for f in FUELS:
            g = r[f][1]
            cur = x[1].setdefault(f, [None, None])
            if r["sur"]:
                cur[1] = g
            else:
                cur[0] = g
        if r.get("eff"):
            x[2] = "rate change during the quarter"
    return dict(sorted(js.items(), key=lambda kv: kv[1][0]))


def re_slug(n):
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")


def label(d):
    return f'{QN[d["q"]]} quarter {d["year"]}'


def money(x):
    return "–" if x is None else f"${x:.4f}".rstrip("0").rstrip(".") if x else "$0"


def calculator(qs):
    data = {d["quarter"]: {"l": label(d), "p": d["period"], "s": d["source"], "r": compact(d)} for d in qs}
    qopts = "".join(f'<option value="{d["quarter"]}">{e(label(d))}</option>' for d in reversed(qs))
    fopts = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in FUELS.items())
    f = lambda n, l, v="": f'<label class="f">{l}<input name="{n}" inputmode="decimal" autocomplete="off" value="{v}"></label>'
    return f"""<style>#ifta .row{{grid-template-columns:1fr}}#ifta .jrow{{grid-template-columns:1fr 1fr}}#ifta .jrow label:first-child{{grid-column:1/-1}}@media(min-width:600px){{#ifta .row{{grid-template-columns:1fr 1fr}}#ifta .jrow{{grid-template-columns:2fr 1fr 1fr}}#ifta .jrow label:first-child{{grid-column:auto}}}}</style><div class="calc">
<form class="panel" id="ifta" novalidate><h2>Quarter and fuel</h2>
<div class="row"><label class="f">Rates for<select name="q">{qopts}</select></label><label class="f">Fuel<select name="fuel">{fopts}</select></label></div>
<h2 style="margin-top:20px">Whole fleet, all miles</h2>
<div class="row">{f("tm", "Total miles", "")}{f("tg", "Total gallons", "")}</div>
<p class="note" style="margin:8px 0 0">All miles and all fuel for the quarter, including non-IFTA states and countries. IFTA uses fleet miles per gallon, rounded to two decimals.</p>
<h2 style="margin-top:20px">Miles and fuel by jurisdiction</h2>
<div id="jrows"></div>
<button type="button" class="btn ghost" id="addj" style="margin-top:10px">Add jurisdiction</button>
</form>
<aside class="result" aria-live="polite"><div class="k" id="dk">Net tax due</div><div class="v" id="net">–</div><div class="bar"></div>
<dl><dt>Fleet MPG</dt><dd id="mpg">–</dd><dt>Tax on fuel used</dt><dd id="due">–</dd><dt>Credit for tax-paid fuel</dt><dd id="cr">–</dd><dt>Surcharges</dt><dd id="sur">–</dd></dl>
<p class="msg" id="qmsg"></p></aside></div>
<div class="tablewrap" style="margin-top:20px"><table id="itab"><thead><tr><th>Jurisdiction</th><th>Rate $/gal</th><th>Taxable gallons</th><th>Tax</th><th>Surcharge</th><th>Tax-paid credit</th><th>Net</th></tr></thead><tbody></tbody></table></div>
<p class="note" id="inotes"></p>
<script type="application/json" id="iftadata">{json.dumps(data, separators=(",", ":"))}</script>
<script>(function(){{var D=JSON.parse(document.getElementById('iftadata').textContent),F=document.getElementById('ifta'),R=document.getElementById('jrows'),$=function(i){{return document.getElementById(i);}};
function n(x){{x=String(x||'').replace(/[$,\\s]/g,'');return x===''?null:parseFloat(x);}}
function usd(x){{return (x<0?'−$':'$')+Math.abs(x).toLocaleString('en-US',{{minimumFractionDigits:2,maximumFractionDigits:2}});}}
function opts(){{var r=D[F.elements.q.value].r;return '<option value="">Choose…</option>'+Object.keys(r).map(function(j){{return '<option value="'+j+'">'+r[j][0]+' ('+j+')</option>';}}).join('');}}
function addRow(j,m,g){{var d=document.createElement('div');d.className='row jrow';d.style.marginTop='8px';
d.innerHTML='<label class="f">Jurisdiction<select name="j">'+opts()+'</select></label><label class="f">Taxable miles<input name="m" inputmode="decimal" autocomplete="off"></label><label class="f">Tax-paid gallons<input name="g" inputmode="decimal" autocomplete="off"></label>';
R.appendChild(d);if(j)d.querySelector('select').value=j;if(m)d.querySelector('[name=m]').value=m;if(g)d.querySelector('[name=g]').value=g;}}
function refresh(){{R.querySelectorAll('select').forEach(function(s){{var v=s.value;s.innerHTML=opts();s.value=v;}});}}
function go(){{var Q=D[F.elements.q.value],fu=F.elements.fuel.value,tm=n(F.elements.tm.value),tg=n(F.elements.tg.value),tb=document.querySelector('#itab tbody');
$('qmsg').innerHTML='Rates for '+Q.l+' ('+Q.p+'), U.S. dollars per gallon, from New York State’s <a href="'+Q.s+'" rel="noopener">IFTA-105 rate sheet</a>.';
var mpg=(tm&&tg&&tg>0)?Math.round(tm/tg*100)/100:null;$('mpg').textContent=mpg?mpg.toFixed(2):'–';
var due=0,cr=0,su=0,rows='',notes=[];
R.querySelectorAll('.jrow').forEach(function(d){{var j=d.querySelector('select').value,m=n(d.querySelector('[name=m]').value)||0,g=n(d.querySelector('[name=g]').value)||0;if(!j)return;
var x=Q.r[j],rt=x[1][fu]||[null,null],rate=rt[0],s=rt[1]||0,tgal=mpg?Math.round(m/mpg):0;
if(rate===null){{notes.push(x[0]+' has no IFTA '+F.elements.fuel.selectedOptions[0].text.toLowerCase()+' rate this quarter'+(j==='OR'&&fu==='D'?' (Oregon taxes trucks by weight-mile instead)':'')+'; it counts as $0.');rate=0;}}
if(x[2])notes.push(x[0]+': '+x[2]+'. Check the rate sheet for the dates.');
var t=tgal*rate,sc=tgal*s,c=g*rate,net=t+sc-c;due+=t;su+=sc;cr+=c;
rows+='<tr><td>'+x[0]+'</td><td>$'+rate.toFixed(4)+(s?' + $'+s.toFixed(4)+' surcharge':'')+'</td><td>'+tgal.toLocaleString('en-US')+'</td><td>'+usd(t)+'</td><td>'+(s?usd(sc):'–')+'</td><td>'+usd(c)+'</td><td><b>'+usd(net)+'</b></td></tr>';}});
tb.innerHTML=rows||'<tr><td colspan="7" class="note">Add miles by jurisdiction to see the breakdown.</td></tr>';
if(!mpg){{['net','due','cr','sur'].forEach(function(i){{$(i).textContent='–';}});$('inotes').textContent='Enter total miles and total gallons first.';return;}}
var net=due+su-cr;$('dk').textContent=net<0?'Net credit (refund or carry-forward)':'Net tax due';$('net').textContent=usd(Math.abs(net));
$('due').textContent=usd(due);$('cr').textContent=usd(cr);$('sur').textContent=su?usd(su):'–';$('inotes').textContent=notes.join(' ');}}
$('addj').addEventListener('click',function(){{addRow();}});F.elements.q.addEventListener('change',function(){{refresh();go();}});F.addEventListener('input',go);F.addEventListener('change',go);
addRow('TX','',''); addRow('OK','',''); addRow('AR','','');go();}})();</script>"""


def usd(x):
    """$0.20, $0.4745: at least two decimals."""
    a, b = f"{x:.4f}".rstrip("0").split(".")
    return f"${a}.{b.ljust(2, '0')}"


def full(x, fuel="D"):
    """Rate plus surcharge for one fuel, or None."""
    r, s = x[1].get(fuel, [None, None])
    return None if r is None else round(r + (s or 0), 4)


def diesel_changes(d, prev):
    """[(name, old, new)] of jurisdictions whose diesel rate (with surcharge) differs from the quarter before."""
    a, b = compact(prev), compact(d)
    return [(b[j][0], full(a[j]), full(b[j])) for j in b if j in a and None not in (full(a[j]), full(b[j])) and full(a[j]) != full(b[j])]


def summary(d, prev):
    js = compact(d)
    link = lambda n: f'<a href="/ifta-fuel-tax-rates/{re_slug(n)}/">{e(n)}</a>'
    ranked = sorted((full(x), x[0]) for x in js.values() if full(x) is not None)
    lst = lambda rows: ", ".join(f"{link(n)} ({usd(r)})" for r, n in rows)
    ca = sum(1 for j in js if j in CANADA)
    out = (f"<h2>Lowest and highest diesel rates</h2><p>The sheet covers {len(js)} jurisdictions: {len(js) - ca} U.S. states and {ca} Canadian provinces. "
           f"Counting surcharges, the lowest diesel rates in the {label(d)} are {lst(ranked[:5])}. The highest are {lst(ranked[::-1][:5])}.</p>"
           "<p>A low rate does not make fuel bought there cheaper overall for an IFTA carrier: tax is owed where the miles are driven, and tax paid at the pump is credited. "
           "Compare pump prices without the state tax when choosing where to fill up.</p>")
    if prev:
        ch = diesel_changes(d, prev)
        us = [c for c in ch if re_slug(c[0]) not in {re_slug(js[j][0]) for j in js if j in CANADA}]
        cn = len(ch) - len(us)
        out += f"<h2>What changed from the {label(prev)}</h2>"
        if us:
            trs = "".join(f'<tr><td>{link(n)}</td><td class="num">{usd(o)}</td><td class="num">{usd(w)}</td><td class="num">{"+" if w > o else "−"}{usd(round(abs(w - o), 4))}</td></tr>' for n, o, w in us)
            out += (f"<p>{len(us)} U.S. {'state has' if len(us) == 1 else 'states have'} a different diesel rate:</p>" f'<div class="tablewrap"><table><thead><tr><th>State</th><th class="num">{e(label(prev))}</th><th class="num">{e(label(d))}</th><th class="num">Change</th></tr></thead>'
                    f"<tbody>{trs}</tbody></table></div>")
        else:
            out += "<p>No U.S. state changed its diesel rate.</p>"
        if cn:
            out += f"<p style=\"margin-top:14px\">{cn} Canadian {'province also shows' if cn == 1 else 'provinces also show'} a different figure. The sheet converts their rates to U.S. dollars each quarter, so those can move with the exchange rate alone.</p>"
    return f'<div class="prose">{out}</div>'


def state_text(j, qs):
    """Where one jurisdiction stands, how it moved, and what 1,000 miles there cost."""
    d = qs[-1]
    js = compact(d)
    r, name = full(js[j]), js[j][0]
    if r is None:
        return ""
    vals = [full(x) for x in js.values() if full(x) is not None]
    above, same = sum(v > r for v in vals), sum(v == r for v in vals) - 1
    out = f"<p>{above} of the other {len(vals) - 1} jurisdictions with a diesel rate charge more than {e(name)} in the {label(d)} and {len(vals) - 1 - above - same} charge less" + (f"; {same} charge{'s' if same == 1 else ''} the same" if same else "") + ". Surcharges are counted.</p>"
    if len(qs) > 1:
        o = compact(qs[-2]).get(j)
        o = full(o) if o else None
        if o is not None:
            out += f"<p>The diesel rate is unchanged from the {label(qs[-2])}.</p>" if o == r else (
                f"<p>In the {label(qs[-2])} it was {usd(o)}, so it went {'up' if r > o else 'down'} by {usd(round(abs(r - o), 4))} a gallon"
                + (". The provincial rate is converted to U.S. dollars each quarter, so part or all of that can be the exchange rate" if j in CANADA else "") + ".</p>")
    gal = round(1000 / 6.5)
    out += f"<p>Example: a fleet averaging 6.5 miles per gallon that drives 1,000 taxable miles in {e(name)} has {gal} taxable gallons, or ${gal * r:.2f} in diesel tax before any credit for fuel bought there.</p>"
    return f"<h2>How {e(name)} compares</h2>{out}"


FEDERAL_GAS = 0.184  # 18.3 cents excise tax + 0.1 cent LUST fee, 26 U.S.C. 4081; EIA FAQ 10


def gas_text(j, qs):
    """The state's gasoline rate from the same sheet: rank, change and the federal tax on top.
    IFTA surcharges are left out: Kentucky and Virginia charge them to carriers on their return, not at the pump."""
    if j in CANADA:
        return ""
    d = qs[-1]
    js = compact(d)
    base = lambda x: x[1].get("G", [None, None])[0]
    when = lambda q: f'{QN[q["q"]]} quarter of {q["year"]}'
    name, r = js[j][0], base(js[j])
    h = f"<h2>{e(name)} gas tax</h2>"
    if r is None:
        return h + (f"<p>The IFTA sheet for the {when(d)} lists no gasoline rate for {e(name)}. That does not mean gasoline is untaxed there: it only means the state does not collect tax on gasoline through IFTA. "
                    "Ask the state’s tax or transportation agency for its pump tax.</p>")
    states = [base(x) for k, x in js.items() if k not in CANADA and base(x) is not None]
    above, below = sum(v > r for v in states), sum(v < r for v in states)
    verb = lambda n: "charges" if n == 1 else "charge"
    out = f"<p>The state gasoline rate for {e(name)} in the {when(d)} is <b>{usd(r)} per gallon</b>. Of the {len(states)} states with a gasoline rate on the sheet, {above} {verb(above)} more and {below} {verb(below)} less."
    dz = js[j][1].get("D", [None, None])[0]
    if dz is not None:
        out += " Diesel is taxed at the same rate." if dz == r else f" Diesel is taxed {usd(round(abs(dz - r), 4))} a gallon {'more' if dz > r else 'less'}."
    out += "</p>"
    o = compact(qs[-2]).get(j) if len(qs) > 1 else None
    o = base(o) if o else None
    if o is not None:
        out += (f"<p>It has not changed since the {when(qs[-2])}." if o == r else f"<p>It was {usd(o)} in the {when(qs[-2])}, so it went {'up' if r > o else 'down'} by {usd(round(abs(r - o), 4))} a gallon.") + "</p>"
    out += (f"<p>The federal tax on gasoline is a further $0.184 a gallon. The two rates add up to {usd(round(r + FEDERAL_GAS, 4))} a gallon, or ${15 * (r + FEDERAL_GAS):.2f} on 15 gallons. "
            "What you pay at the pump can differ: city and county fuel taxes, inspection fees and sales tax on fuel are not always part of the IFTA rate.</p>"
            '<p class="note">Federal rate: <a href="https://www.eia.gov/tools/faqs/faq.php?id=10&amp;t=5" rel="noopener">U.S. Energy Information Administration</a>. State rate: IFTA-105 rate sheet.</p>')
    return h + out


def rate_table(d, fuels=("D", "G")):
    js = compact(d)
    head = "".join(f"<th>{FUELS[f]} $/gal</th>" for f in fuels)
    body = ""
    for j, (name, rates, note) in js.items():
        cells = ""
        for f in fuels:
            r, s = rates.get(f, [None, None])
            cells += f'<td>{"No IFTA rate" if r is None else money(r)}{f" + {money(s)} surcharge" if s else ""}</td>'
        body += f'<tr><td><a href="/ifta-fuel-tax-rates/{re_slug(name)}/">{e(name)}</a> <span class="note">({j}{", Canada" if j in CANADA else ""})</span>{" *" if note else ""}</td>{cells}</tr>'
    return f'<div class="tablewrap"><table><thead><tr><th>Jurisdiction</th>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def build(pages, page, intro, others, data_dir):
    qs = load(data_dir)
    if not qs:
        return None
    latest = qs[-1]
    crumbs = [("/", "LoadAndDuty")]

    url = "/ifta-calculator/"
    body = intro("IFTA fuel tax calculator",
                 f"Estimate your quarterly IFTA return: fleet MPG, taxable gallons, tax and credits for each state and province, with rates for the {label(latest)}.",
                 crumbs + [(url, "IFTA calculator")])
    body += f"""<section><div class="wrap">{calculator(qs)}</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How the IFTA calculation works</h2>
<ol><li><b>Fleet MPG.</b> Divide the total miles your qualified vehicles drove in the quarter, everywhere, by the total gallons they used. Round to two decimals.</li>
<li><b>Taxable gallons.</b> For each jurisdiction, divide the taxable miles driven there by the fleet MPG.</li>
<li><b>Tax.</b> Multiply taxable gallons by that jurisdiction’s rate for the quarter. Kentucky and Virginia add a surcharge on the same gallons.</li>
<li><b>Credit.</b> Subtract the gallons you bought there with fuel tax already paid at the pump, times the same rate. Surcharges get no credit.</li>
<li><b>Net.</b> Add up every jurisdiction. Your base jurisdiction collects the total and pays each state and province its share.</li></ol>
<h2>Due dates</h2>
<p>Quarterly returns are due on the last day of the month after the quarter ends: April 30, July 31, October 31 and January 31. You file in your base jurisdiction, even for quarters with no travel.</p>
<h2>Fuel tax holidays in late 2026</h2>
<p>Several states cut or suspended fuel tax for part of the fourth quarter of 2026, so some jurisdictions will have two rates in that quarter. When New York publishes the fourth-quarter rate sheet, this calculator switches to it automatically and flags any jurisdiction whose rate changed mid-quarter. Until then, the rates shown are the latest published quarter.</p>
<p class="note">This is an estimate, not a tax return. Rates are U.S. dollars per gallon from New York State Department of Taxation and Finance’s IFTA-105 rate sheet, which lists the final rates for all IFTA jurisdictions. Your base jurisdiction’s return and instructions are the final word.</p>
<p><a href="/ifta-fuel-tax-rates/">See the full rate table by state and province</a></p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>"""
    pages[url] = page(url, f"IFTA Fuel Tax Calculator ({label(latest)} rates) | LoadAndDuty",
                      "Free IFTA calculator: fleet MPG, taxable gallons, tax, surcharges and tax-paid credits by state and province, with the latest quarterly rates.", body, url)

    rurl = "/ifta-fuel-tax-rates/"
    arch = " · ".join(f'<a href="{rurl if d is latest else rurl + d["quarter"].lower() + "/"}">{e(label(d))}</a>' for d in reversed(qs))

    def rates_page(d, u, latest_page):
        prev = qs[qs.index(d) - 1] if qs.index(d) else None
        h1 = "IFTA fuel tax rates" + ("" if latest_page else f", {label(d)}")
        b = intro(h1, f"Diesel and gasoline rates for every IFTA state and province, {e(label(d))} ({e(d['period'])}), in U.S. dollars per gallon.",
                  crumbs + [(rurl, "IFTA fuel tax rates")] + ([] if latest_page else [(u, label(d))]))
        b += f"""<section><div class="wrap">
<p><a class="btn" href="/ifta-calculator/">Open the IFTA calculator</a></p>
{rate_table(d)}
<p class="note" style="margin-top:10px">* Rate changed during the quarter; check the source sheet for the dates. “No IFTA rate” means the jurisdiction does not collect tax on that fuel through IFTA (Oregon taxes heavy trucks by weight-mile instead of diesel tax). Canadian rates are converted to U.S. dollars per gallon on the official sheet.</p>
<p class="note">Source: New York State Department of Taxation and Finance, <a href="{e(d['source'])}" rel="noopener">IFTA-105 rate sheet</a>. Other fuels (biodiesel, propane, CNG, ethanol) are in the calculator.</p>
{summary(d, prev)}
<p>Other quarters: {arch}</p></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(rurl)}</div></section>"""
        title = f"IFTA Fuel Tax Rates {label(d)}: diesel and gasoline by state | LoadAndDuty"
        pages[u] = page(u, title, f"IFTA diesel and gasoline tax rates for all U.S. states and Canadian provinces, {label(d)} ({d['period']}), with surcharges.", b, "/ifta-calculator/")

    # one page per jurisdiction, all quarters on file
    allj = compact(latest)
    for j, (name, _, _) in allj.items():
        slug = re_slug(name)
        ju = f"{rurl}{slug}/"
        trs = ""
        for d in reversed(qs):
            x = compact(d).get(j)
            if not x:
                continue
            cells = ""
            for f in FUELS:
                r, sc = x[1].get(f, [None, None])
                cells += f'<td>{"–" if r is None else money(r)}{f" + {money(sc)}" if sc else ""}</td>'
            trs += f'<tr><td><a href="{rurl if d is latest else rurl + d["quarter"].lower() + "/"}">{e(label(d))}</a>{" *" if x[2] else ""}</td>{cells}</tr>'
        dz, sz = allj[j][1].get("D", [None, None])
        lead = (f"The {label(latest)} IFTA diesel rate for {e(name)} is <b>{money(dz)}</b> per gallon" + (f" plus a {money(sz)} surcharge" if sz else "") + "."
                if dz is not None else f"{e(name)} has no IFTA diesel rate in the {label(latest)}.")
        where = "province" if j in CANADA else "state"
        b = intro(f"{name} IFTA fuel tax rates", lead, crumbs + [(rurl, "IFTA fuel tax rates"), (ju, name)])
        b += f"""<section><div class="wrap"><div class="tablewrap"><table><thead><tr><th>Quarter</th>{"".join(f"<th>{FUELS[f]}</th>" for f in FUELS)}</tr></thead><tbody>{trs}</tbody></table></div>
<p class="note" style="margin-top:8px">U.S. dollars per gallon{", converted from Canadian dollars per liter on the official sheet" if j in CANADA else ""}. “–” means no IFTA rate for that fuel. * Rate changed during the quarter.</p>
<div class="prose">{state_text(j, qs)}{gas_text(j, qs)}<h2>Using these rates</h2>
<p>On an IFTA return, miles driven in {e(name)} are turned into taxable gallons using your fleet’s miles per gallon, then multiplied by the rate for the quarter. Fuel bought in the {where} with tax paid at the pump earns a credit at the same rate{"; the surcharge is charged on taxable gallons but gets no credit" if sz else ""}.</p>
<p><a class="btn" href="/ifta-calculator/">Calculate your IFTA return</a></p>
<p class="note">Source: New York State Department of Taxation and Finance, IFTA-105 rate sheets. <a href="{rurl}">All jurisdictions</a></p>
<h2>Other jurisdictions</h2><p>{" · ".join(f'<a href="{rurl}{re_slug(n2)}/">{e(n2)}</a>' for j2, (n2, _, _) in allj.items() if j2 != j)}</p>
<p><a href="/guides/ifta-quarterly-return/">How to file an IFTA quarterly return</a> · <a href="/diesel-prices/">This week’s diesel prices</a></p></div></div></section>"""
        kind = "Fuel Tax" if j in CANADA else "Gas and Diesel Tax"
        pages[ju] = page(ju, f"{name} {kind}: IFTA rates, {label(latest)} | LoadAndDuty",
                         f"{name} IFTA fuel tax rates by quarter: diesel, gasoline, biodiesel, propane, CNG and ethanol per gallon, with surcharges.", b, "/ifta-calculator/")

    rates_page(latest, rurl, True)
    for d in qs[:-1]:
        rates_page(d, f"{rurl}{d['quarter'].lower()}/", False)
    return {"quarter": label(latest)}

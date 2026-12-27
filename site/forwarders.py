"""Freight forwarder directory: /freight-forwarders/, one page per country and one per company."""
import json
from html import escape as e
from forwarders_data import COUNTRIES, COMPANIES, FIND, CHECKED, NOTES
from forwarder_notes import WRITTEN
import page_notes

MODES = {"air": "Air freight", "ocean": "Ocean freight", "road": "Road freight", "rail": "Rail freight", "customs": "Customs brokerage",
         "warehousing": "Warehousing", "courier": "Courier and parcel", "project": "Project cargo"}
KIND = {"global": "Global network", "regional": "Regional network", "national": "National"}
CNAME = {c[0]: c[1] for c in COUNTRIES}
CSLUG = {c[0]: c[2] for c in COUNTRIES}


def rows():
    out = []
    for name, slug, hq, kind, modes, site, note in COMPANIES:
        out.append({"n": name, "s": slug, "hq": hq, "k": kind, "m": modes.split(), "w": site, "f": FIND.get(slug, ""), "d": note})
    return out


def card(c, link=True):
    title = f'<a href="/freight-forwarders/company/{c["s"]}/">{e(c["n"])}</a>' if link else e(c["n"])
    chips = " ".join(f'<span class="chip">{e(MODES[m])}</span>' for m in c["m"])
    find = f' <a class="btn ghost" href="{e(c["f"])}" rel="noopener" target="_blank">Find an office</a>' if c["f"] else ""
    return (f'<article class="fw"><h3>{title}</h3><p class="note" style="margin:2px 0 8px">{e(KIND[c["k"]])} · Headquarters: '
            f'<a href="/freight-forwarders/{CSLUG[c["hq"]]}/">{e(CNAME[c["hq"]])}</a></p><p>{e(c["d"])}</p><p class="chips">{chips}</p>'
            f'<p class="acts"><a class="btn" href="{e(c["w"])}" rel="noopener" target="_blank">Website</a>{find}</p></article>')


REGION_THE = {"Americas": "the Americas", "Middle East and Africa": "the Middle East and Africa"}
THE = {"US", "GB", "AE", "NL", "PH"}


def the(code):
    return ("the " if code in THE else "") + CNAME[code]


def by_service(local, gl, code):
    """Table: for each service, who is based in the country and how many global networks offer it."""
    trs = ""
    for m, label in MODES.items():
        names = ", ".join(f'<a href="/freight-forwarders/company/{c["s"]}/">{e(c["n"])}</a>' for c in local if m in c["m"])
        g = sum(m in c["m"] for c in gl)
        if names or g:
            trs += f'<tr><td>{e(label)}</td><td>{names or "None listed"}</td><td class="num">{g}</td></tr>'
    return (f'<h2 style="margin-top:32px">Who offers what in {e(the(code))}</h2><div class="tablewrap"><table><thead><tr><th>Service</th><th>Headquartered here</th>'
            f'<th class="num">Other global networks</th></tr></thead><tbody>{trs}</tbody></table></div>')


def count_text(local, gl, code, region, countries):
    n = len(local)
    kinds = {k: sum(c["k"] == k for c in local) for k in KIND}
    parts = [f"{v} {'global network' if k == 'global' else 'regional network' if k == 'regional' else 'national company'}{'s' if v != 1 and k != 'national' else ''}"
             if not (k == "national" and v != 1) else f"{v} national companies" for k, v in kinds.items() if v]
    near = " · ".join(f'<a href="/freight-forwarders/{c[2]}/">{e(c[1])}</a>' for c in countries if c[3] == region and c[0] != code)
    text = (f"<p>This directory lists {n} {'company' if n == 1 else 'companies'} headquartered in {e(the(code))} ({', '.join(parts)}) and {len(gl)} global networks based elsewhere. "
            "The list is a selection, not a count of every forwarder in the country.</p>")
    return text, near


CSS = """<style>.prose .tablewrap{margin:0 0 16px}.fwlist{display:grid;gap:14px}@media(min-width:760px){.fwlist{grid-template-columns:1fr 1fr}}
.fw{background:#fff;border:1px solid #DFE1E6;border-radius:14px;padding:16px 18px}.fw h3{margin:0;font-size:19px}.fw h3 a{color:inherit;text-decoration:none}
.fw p{margin:0 0 8px}.chips{display:flex;flex-wrap:wrap;gap:6px}.chip{font-size:13px;background:#F2F3F5;border-radius:999px;padding:3px 10px}
.acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px!important}.btn.ghost{background:#fff;color:#C2381F;border:1.5px solid #C2381F}
.fwf{display:grid;gap:10px}@media(min-width:760px){.fwf{grid-template-columns:2fr 1.4fr 1.4fr 1.2fr}}
.clist{columns:2;gap:24px;padding:0;list-style:none}@media(min-width:760px){.clist{columns:4}}.clist li{margin:0 0 6px;break-inside:avoid}.panel dl.rows dt{font-weight:700;margin-top:10px}.panel dl.rows dt:first-child{margin-top:0}.panel dl.rows dd{margin:2px 0 0;overflow-wrap:anywhere}</style>"""

SEARCH_JS = r"""<script>(function(){var D=JSON.parse(document.getElementById('fwdata').textContent),F=document.getElementById('fwf'),O=document.getElementById('fwout'),C=document.getElementById('fwcount');
var M=__MODES__,K=__KIND__,N=__CN__,S=__CS__;
function esc(s){return String(s).replace(/[&<>"]/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m];});}
function card(c){return '<article class="fw"><h3><a href="/freight-forwarders/company/'+c.s+'/">'+esc(c.n)+'</a></h3><p class="note" style="margin:2px 0 8px">'+K[c.k]+' · Headquarters: <a href="/freight-forwarders/'+S[c.hq]+'/">'+esc(N[c.hq])+'</a></p><p>'+esc(c.d)+'</p><p class="chips">'+
c.m.map(function(m){return '<span class="chip">'+M[m]+'</span>';}).join(' ')+'</p><p class="acts"><a class="btn" href="'+esc(c.w)+'" rel="noopener" target="_blank">Website</a>'+(c.f?' <a class="btn ghost" href="'+esc(c.f)+'" rel="noopener" target="_blank">Find an office</a>':'')+'</p></article>';}
function run(){var q=F.q.value.trim().toLowerCase(),co=F.c.value,m=F.m.value,k=F.k.value;
var r=D.filter(function(c){return (!q||c.n.toLowerCase().indexOf(q)>=0||c.d.toLowerCase().indexOf(q)>=0)&&(!m||c.m.indexOf(m)>=0)&&(!k||c.k===k)&&(!co||c.hq===co||c.k==='global');});
if(co)r.sort(function(a,b){return (b.hq===co)-(a.hq===co);});
var h=co?r.filter(function(c){return c.hq===co;}).length:0;C.textContent=co?h+' headquartered in '+N[co]+', plus '+(r.length-h)+' global networks (check their office finders for local branches)':r.length+(r.length===1?' company':' companies');
O.innerHTML=r.length?r.map(card).join(''):'<p class="notice">No company matches. Clear a filter or try a shorter name.</p>';}
['input','change'].forEach(function(t){F.addEventListener(t,run);});F.addEventListener('submit',function(ev){ev.preventDefault();run();});
var p=new URLSearchParams(location.search);if(p.get('q'))F.q.value=p.get('q');if(p.get('country'))F.c.value=p.get('country');run();})();</script>"""


def build(pages, page, intro, others):
    data = rows()
    by = {c["s"]: c for c in data}
    globals_ = [c for c in data if c["k"] == "global"]
    used = {c["hq"] for c in data}
    countries = [c for c in COUNTRIES if c[0] in used]

    def opts(items, empty):
        return f'<option value="">{empty}</option>' + "".join(f'<option value="{v}">{e(t)}</option>' for v, t in items)

    form = (f'<form id="fwf" class="panel" role="search"><h2>Search the directory</h2><div class="fwf">'
            '<label class="f">Company name<input name="q" autocomplete="off" placeholder="e.g. DSV"></label>'
            f'<label class="f">Country<select name="c">{opts([(c[0], c[1]) for c in countries], "All countries")}</select></label>'
            f'<label class="f">Service<select name="m">{opts(MODES.items(), "All services")}</select></label>'
            f'<label class="f">Network<select name="k">{opts(KIND.items(), "Any size")}</select></label></div></form>')
    regions = {}
    for c in countries:
        regions.setdefault(c[3], []).append(c)
    clist = "".join(f'<h3>{e(r)}</h3><ul class="clist">' + "".join(f'<li><a href="/freight-forwarders/{c[2]}/">{e(c[1])}</a></li>' for c in cs) + "</ul>"
                    for r, cs in regions.items())
    js = (SEARCH_JS.replace("__MODES__", json.dumps(MODES)).replace("__KIND__", json.dumps(KIND))
          .replace("__CN__", json.dumps(CNAME)).replace("__CS__", json.dumps(CSLUG)))
    about = f"""<div class="prose"><h2>About this directory</h2>
<p>The directory lists large international freight forwarders and the leading logistics companies headquartered in each country, with links to their official websites and to the office finder or contact page on those websites. It is not a ranking, nobody pays to be listed, no country is excluded, and LoadAndDuty is not affiliated with any company shown.</p>
<p>Global networks have their own offices or partner agents in most countries; use the company’s office finder to see the branches near you. Each website and office link was checked on {CHECKED}, and the links are re-checked every month.</p>
<p class="note">See <a href="/editorial-policy/#directory">how companies are listed</a>. Spot a mistake or want to suggest a company? Use the <a href="/contact/">contact page</a>.</p></div>"""

    url = "/freight-forwarders/"
    body = intro("Freight forwarder directory", f"Find major freight forwarders and logistics companies by country and service, with their official websites and office finders. {len(data)} companies, {len(countries)} countries.",
                 [("/", "LoadAndDuty"), (url, "Freight forwarders")])
    body += f"""{CSS}<section><div class="wrap">{form}<p class="note" id="fwcount" aria-live="polite" style="margin:14px 0 10px"></p><div class="fwlist" id="fwout">{"".join(card(c) for c in data)}</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Browse by country</h2>{clist}{about}</div></section>
<section style="padding-top:0"><div class="wrap"><h2>Tools</h2>{others(url)}</div></section>
<script type="application/json" id="fwdata">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>{js}"""
    pages[url] = page(url, "Freight Forwarder Directory: major forwarders by country, websites and office finders | LoadAndDuty",
                      f"Directory of {len(data)} major freight forwarders and logistics companies in {len(countries)} countries, with official websites, office finders and services.", body, url)

    for code, name, slug, region in countries:
        local = [c for c in data if c["hq"] == code]
        gl = [c for c in globals_ if c["hq"] != code]
        u = f"/freight-forwarders/{slug}/"
        names = ", ".join(c["n"] for c in local[:3])
        body = intro(f"Freight forwarders in {the(code)}", f"Logistics companies headquartered in {e(the(code))}, and the global networks with offices there. Links go to each company’s own website and office finder.",
                     [("/", "LoadAndDuty"), (url, "Freight forwarders"), (u, name)])
        text, near = count_text(local, gl, code, region, countries)
        body += f"""{CSS}<section><div class="wrap">{text}<h2>Headquartered in {e(the(code))}</h2><div class="fwlist">{"".join(card(c) for c in local)}</div>
{by_service(local, gl, code)}
{f'<div class="prose">{WRITTEN.get(code) or NOTES[code]["html"]}</div>' if code in WRITTEN or code in NOTES else ""}
<h2 style="margin-top:32px">Global networks with offices worldwide</h2><p class="note">These companies run offices or partner agents in most countries. Use “Find an office” to see their branches in {e(the(code))}.</p>
<div class="fwlist">{"".join(card(c) for c in gl)}</div>
<p style="margin-top:24px"><a href="{url}?country={code}">Search all companies for {e(the(code))}</a></p>
<h2>Other countries in {e(REGION_THE.get(region, region))}</h2><p>{near}</p>
<p class="note">Not a ranking and no paid listings. Links checked {CHECKED}.</p></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Tools</h2>{others(u)}</div></section>"""
        pages[u] = page(u, f"Freight forwarders in {the(code)}: {names} and global networks | LoadAndDuty",
                        f"Major freight forwarders and logistics companies in {the(code)}: {names}, plus global networks, with official websites and office finders.", body, url)

    for c in data:
        u = f"/freight-forwarders/company/{c['s']}/"
        hq = CNAME[c["hq"]]
        same = [x for x in data if x["hq"] == c["hq"] and x["s"] != c["s"]]
        rel = f'<h2>Other companies headquartered in {e(hq)}</h2><div class="fwlist">{"".join(card(x) for x in same)}</div>' if same else ""
        find_dd = f'<dt>Office finder</dt><dd><a href="{e(c["f"])}" rel="noopener" target="_blank">{e(c["f"])}</a></dd>' if c["f"] else ""
        body = intro(c["n"], e(c["d"]), [("/", "LoadAndDuty"), (url, "Freight forwarders"), (u, c["n"])])
        body += f"""{CSS}<section><div class="wrap"><div class="panel"><dl class="rows" style="margin:0">
<dt>Headquarters</dt><dd><a href="/freight-forwarders/{CSLUG[c['hq']]}/">{e(hq)}</a></dd><dt>Network</dt><dd>{e(KIND[c['k']])}</dd>
<dt>Services</dt><dd>{e(", ".join(MODES[m] for m in c['m']))}</dd><dt>Official website</dt><dd><a href="{e(c['w'])}" rel="noopener" target="_blank">{e(c['w'])}</a></dd>{find_dd}</dl>
<p class="acts"><a class="btn" href="{e(c['w'])}" rel="noopener" target="_blank">Visit website</a>{f' <a class="btn ghost" href="{e(c["f"])}" rel="noopener" target="_blank">Find an office</a>' if c["f"] else ""}</p></div>
{page_notes.company(c['s'])}<p class="note" style="margin-top:12px">For quotes, branch addresses and phone numbers, use the company’s own website. LoadAndDuty is not affiliated with {e(c['n'])}. Links checked {CHECKED}.</p>
{rel}<p style="margin-top:24px"><a href="{url}">Back to the directory</a></p></div></section>"""
        pages[u] = page(u, f"{c['n']}: website, office finder and services | LoadAndDuty",
                        f"{c['n']}: {c['d']} Official website, office finder and freight services.", body, url)
    return len(data), len(countries)

"""DOT and MC number lookup pages. Data shards are built weekly by pipelines/fmcsa_carriers.py into carriers/ and copied to /data/carriers/."""
import json, shutil
from html import escape as e

SAFER = "https://safer.fmcsa.dot.gov/query.asp?searchtype=ANY&query_type=queryCarrierSnapshot&query_param=USDOT&query_string="

LOOKUP_JS = r"""<script>(function(){var F=document.getElementById('lk'),o=document.getElementById('lkout');
function esc(s){return String(s).replace(/[&<>"]/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m];});}
function get(u){return fetch(u).then(function(r){if(r.status===404)return {};if(!r.ok)throw new Error(r.status);return r.json();});}
function card(dot,c){var dk=c[7].map(function(d){return esc(d[0]+'-'+d[1])+(d[2]==='A'?'':' <span class="note">('+(d[2]==='I'?'inactive':esc(d[2]||'status unknown'))+')</span>');}).join(', ')||'None';
return '<div class="result" style="position:static;margin-top:16px"><div class="k">USDOT '+dot+'</div><div class="v" style="font-size:clamp(24px,4vw,34px)">'+esc(c[0])+'</div>'+(c[1]?'<div class="k">Doing business as '+esc(c[1])+'</div>':'')+'<div class="bar"></div>'+
'<dl><dt>Location</dt><dd>'+esc([c[2],c[3]].filter(Boolean).join(', '))+'</dd><dt>USDOT status</dt><dd>Active</dd><dt>MC / MX / FF numbers</dt><dd>'+dk+'</dd>'+
'<dt>Operation</dt><dd>'+esc(c[6]||'–')+(c[11]?', for hire':'')+'</dd><dt>Power units</dt><dd>'+(c[4]==null?'–':c[4])+'</dd><dt>Drivers</dt><dd>'+(c[5]==null?'–':c[5])+'</dd>'+
'<dt>Hazmat flag (FMCSA)</dt><dd>'+(c[8]?'Yes':'No')+'</dd><dt>Safety rating</dt><dd>'+({S:'Satisfactory',C:'Conditional',U:'Unsatisfactory'}[c[9]]||'Not rated')+'</dd><dt>Last MCS-150 update</dt><dd>'+esc(c[10]||'–')+'</dd></dl>'+
'<p class="msg">Check operating authority and insurance on <a href="SAFER'+dot+'" rel="noopener">FMCSA SAFER</a> before you book or pay.</p></div>';}
function show(dot){return get('/data/carriers/dot/'+Math.floor(dot/1000)+'.json').then(function(s){var c=s[dot];
o.innerHTML=c?card(dot,c):'<p class="notice" style="margin-top:16px">No active for-hire carrier, broker or forwarder with USDOT '+dot+' in this week’s FMCSA file. It may be inactive, private or intrastate-only. <a href="SAFER'+dot+'" rel="noopener">Search FMCSA SAFER</a>.</p>';});}
function go(ev){if(ev)ev.preventDefault();var q=F.elements.q.value.toUpperCase().replace(/[\s#-]/g,''),t=F.elements.t.value;var m=q.match(/^(MC|MX|FF)?(\d{1,8})$/);
if(!m){o.innerHTML='<p class="note">Enter a number, for example 1234567 or MC123456.</p>';return;}
var n=parseInt(m[2],10),isDock=m[1]||t!=='dot';o.innerHTML='<p class="note">Looking up…</p>';
if(!isDock){history.replaceState(null,'','?dot='+n);show(n).catch(fail);return;}
var pre=m[1]||t.toUpperCase();get('/data/carriers/mc/'+Math.floor(n/1000)+'.json').then(function(s){var d=s[pre+n];history.replaceState(null,'','?'+pre.toLowerCase()+'='+n);
if(!d){o.innerHTML='<p class="notice" style="margin-top:16px">No active entity with '+pre+'-'+n+' in this week’s FMCSA file. Try the USDOT number, or search <a href="https://safer.fmcsa.dot.gov/CompanySnapshot.aspx" rel="noopener">FMCSA SAFER</a>.</p>';return;}return show(d);}).catch(fail);}
function fail(){o.innerHTML='<p class="note">The lookup could not load. Please try again.</p>';}
F.addEventListener('submit',go);var p=new URLSearchParams(location.search);['dot','mc','mx','ff'].forEach(function(k){if(p.get(k)){F.elements.t.value=k;F.elements.q.value=p.get(k);go();}});})();</script>""".replace("SAFER'", SAFER + "'")


def form(default):
    opt = lambda v, t: f'<option value="{v}"{" selected" if v == default else ""}>{t}</option>'
    return (f'<form class="panel" id="lk" role="search"><h2>Look up a carrier or broker</h2><div class="row lkrow">'
            f'<label class="f">Number type<select name="t">{opt("dot", "USDOT")}{opt("mc", "MC")}{opt("ff", "FF")}{opt("mx", "MX")}</select></label>'
            '<label class="f">Number<input name="q" inputmode="numeric" autocomplete="off" placeholder="e.g. 1234567"></label>'
            '<button class="btn" type="submit">Look up</button></div></form><div id="lkout" aria-live="polite"></div>')


def build(pages, page, intro, others, root, dist, checked):
    src = root / "carriers"
    meta = json.loads((src / "meta.json").read_text()) if (src / "meta.json").exists() else None
    if meta:
        shutil.copytree(src / "dot", dist / "data" / "carriers" / "dot")
        shutil.copytree(src / "mc", dist / "data" / "carriers" / "mc")
    status = (f"{meta['records']:,} active carriers, brokers and freight forwarders from FMCSA’s Company Census File, collected {meta['collected']}."
              if meta else "The carrier file is being collected from FMCSA; the lookup will work after the next weekly update.")
    for url, t, default, h1, lede, title, desc in [
        ("/dot-number-lookup/", "dot", "dot", "DOT number lookup",
         "Find a motor carrier, broker or freight forwarder by USDOT number: name, location, MC numbers, fleet size, operation type and safety rating.",
         "DOT Number Lookup: carrier name, MC number, fleet and safety rating | LoadAndDuty",
         "Free USDOT number lookup from FMCSA's Company Census File: carrier name, city, MC/MX/FF numbers, power units, drivers, hazmat and safety rating."),
        ("/mc-number-lookup/", "mc", "mc", "MC number lookup",
         "Find the carrier or broker behind an MC, MX or FF docket number, with its USDOT number, location, fleet size and safety rating.",
         "MC Number Lookup: find a carrier or broker by MC, MX or FF number | LoadAndDuty",
         "Free MC number lookup: find the USDOT number, name, location, fleet and safety rating behind any active MC, MX or FF docket number."),
    ]:
        body = intro(h1, lede, [("/", "LoadAndDuty"), (url, h1)])
        alt = ('<a href="/mc-number-lookup/">Search by MC, MX or FF number instead</a>' if t == "dot" else '<a href="/dot-number-lookup/">Search by USDOT number instead</a>')
        body += f"""<section><div class="wrap">{form(default)}<p class="note" style="margin-top:12px">{e(status)} Updated weekly.</p>
<p>{alt} · <a href="/guides/check-carrier-before-booking/">How to check a carrier before booking</a></p></div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>What the numbers mean</h2>
<ul><li><b>USDOT number:</b> every company that runs commercial vehicles in interstate commerce, or hauls hazardous materials, must register with the Federal Motor Carrier Safety Administration (FMCSA) and gets a USDOT number.</li>
<li><b>MC number:</b> a docket number for operating authority. For-hire carriers that move regulated goods across state lines need one, and so do freight brokers. <b>FF</b> numbers belong to freight forwarders and <b>MX</b> numbers to Mexico-domiciled carriers.</li>
<li><b>MCS-150:</b> the registration form carriers must update every two years. An old date can mean the record is out of date.</li>
<li><b>Hazmat flag:</b> set when the carrier has told FMCSA it carries hazardous materials. It is reported separately from the operation type, so the two can disagree.</li>
<li><b>Safety rating:</b> Satisfactory, Conditional or Unsatisfactory after an FMCSA compliance review. Most carriers have never been rated.</li></ul>
<h2>Before you book a carrier</h2>
<p>This lookup shows the registration data FMCSA publishes in its Company Census File, refreshed weekly. It does not show insurance on file or whether operating authority is active today. Always confirm both on FMCSA’s SAFER and Licensing and Insurance systems before you tender a load or pay an invoice; fraudsters often copy the names and numbers of real carriers.</p>
<p class="note">Source: Federal Motor Carrier Safety Administration, Company Census File (data.transportation.gov). Covers active entities that are authorized for hire or hold an MC/MX/FF number. Phone numbers, email addresses and owner names are not shown. LoadAndDuty is not affiliated with FMCSA.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>{LOOKUP_JS}"""
        pages[url] = page(url, title, desc, body, "/dot-number-lookup/")
    return meta

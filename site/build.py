#!/usr/bin/env python3
"""LoadAndDuty static site. Standard library only. Output: dist/ (published to the `site` branch, deployed by Hostinger)."""
import json, re, shutil
import seo_len
import diesel, carriers, forwarders, ifta, hts, guides, refund, pga, seo, uk_compare, world_compare, zh, es, changes, products, free_tools, legal, dim_carriers
from html import escape as e
from pathlib import Path

SRC = Path(__file__).resolve().parent
DIST = SRC.parent / "dist"
SITE = "https://loadandduty.com"
INDEX = True
GA_ID = "G-DLYW819E6R"
# Consent Mode v2: storage denied by default for the UK, EEA and Switzerland until a consent message is shown.
CONSENT_REGIONS = ["GB", "IS", "LI", "NO", "CH", "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT",
                   "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"]
TAGS = ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
        "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',region:" + json.dumps(CONSENT_REGIONS) + "});"
        "gtag('consent','default',{ad_storage:'granted',ad_user_data:'granted',ad_personalization:'granted',analytics_storage:'granted'});"
        "gtag('js',new Date());gtag('config','" + GA_ID + "');</script>"
        '<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '"></script>')
CSS = " ".join(l.strip() for l in (SRC / "assets" / "site.css").read_text().splitlines())
MARK = ('<svg viewBox="200 770 460 390" aria-hidden="true"><g fill="none" stroke="#FF5236" stroke-width="37" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M238 1035L340 933C356 917 378 915 394 928L398 931C406 938 414 938 422 930L546 806"/>'
        '<path d="M238 1125L360 1003C376 987 398 985 414 998L418 1001C426 1008 434 1008 442 1000L572 873"/></g>'
        '<circle cx="611" cy="820" r="31" fill="#FFA514"/></svg>')
ROUTE = ('<svg class="route" viewBox="0 0 520 300" aria-hidden="true"><g fill="none" stroke-linecap="round" stroke-linejoin="round">'
         + "".join(f'<path d="M{20 + k * 40} {300 - k * 4}L{170 + k * 40} {150 - k * 4}C{186 + k * 40} {134 - k * 4} {208 + k * 40} {132 - k * 4} {224 + k * 40} {146 - k * 4}'
                   f'C{232 + k * 40} {153 - k * 4} {240 + k * 40} {153 - k * 4} {248 + k * 40} {145 - k * 4}L{380 + k * 40} {13 - k * 4}" stroke="#FF5236" stroke-opacity="{0.10 + k * 0.16:.2f}" stroke-width="{6 + k * 2}"/>'
                   for k in range(4)) + '</g><circle cx="500" cy="22" r="11" fill="#FFA514"/></svg>')
CHECKED = "December 9, 2026"

ICONS = {  # small white line icons for tool cards
    "req": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6l1 2h3v16H5V5h3z"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/></svg>',
    "hts": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/><path d="M7.5 5l9 4"/></svg>',
    "duty": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h2M14 11h2M8 15h2M14 15h2M8 18h8"/></svg>',
    "ifta": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 21V5a2 2 0 0 1 2-2h7a2 2 0 0 1 2 2v16M2 21h15M7 7h5v4H7z"/><path d="M15 9h2a2 2 0 0 1 2 2v6a1.5 1.5 0 0 0 3 0V9l-3-3"/></svg>',
    "dir": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/></svg>',
    "dot": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 16V7h11v9M13 10h4l3 3v3h-7"/><circle cx="6" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/><circle cx="18" cy="5" r="3"/><path d="M20.2 7.2L22 9"/></svg>',
    "fuel": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="10" height="18" rx="1"/><path d="M4 10h10M14 7l4 3v8a2 2 0 0 1-4 0v-3"/></svg>',
    "class": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 8l9-5 9 5v8l-9 5-9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/></svg>',
    "pallet": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="7" height="6"/><rect x="13" y="3" width="7" height="6"/><rect x="4" y="11" width="16" height="6"/><path d="M2 19h20M5 19v2M12 19v2M19 19v2"/></svg>',
    "cbm": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="6" width="20" height="12" rx="1"/><path d="M6 6v12M10 6v12M14 6v12M18 6v12"/></svg>',
    "refund": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12a8 8 0 1 0 2.6-5.9"/><path d="M4 4v4h4"/><path d="M12 8v8M14.2 9.8c-.5-.7-1.3-1-2.2-1-1.2 0-2.1.6-2.1 1.6 0 2.2 4.4 1 4.4 3.3 0 1-1 1.6-2.3 1.6-1 0-1.9-.4-2.4-1.1"/></svg>',
    "load": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 8l10-5 10 5v9l-10 5-10-5z"/><path d="M2 8l10 5 10-5M12 13v9"/><path d="M7 10.5v5M17 10.5v5"/></svg>',
    "landed": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18M5 21V10l7-5 7 5v11"/><path d="M9.5 14.5c0-1 1-1.5 2.5-1.5s2.5.6 2.5 1.5-1 1.3-2.5 1.5-2.5.6-2.5 1.5 1 1.5 2.5 1.5 2.5-.5 2.5-1.5M12 11.5v1.5M12 19v1"/></svg>',
    "dim": '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="7" width="14" height="13" rx="1"/><path d="M4 4h14M4 3v2M18 3v2M21 7v13M20 7h2M20 20h2"/></svg>',
}

TOOLS = [
    ("/freight-class-calculator/", "class", "Freight class calculator", "Density and LTL class on the 13-tier scale in effect since July 19, 2025."),
    ("/pallet-calculator/", "pallet", "Pallet calculator", "Boxes per layer and per pallet, stack height, gross weight and the class it lands in."),
    ("/cbm-calculator/", "cbm", "CBM and container calculator", "Cubic meters, sea and air chargeable weight, and how full a 20', 40' or 40' HC gets."),
    ("/revenue-ton-calculator/", "cbm", "Revenue ton calculator", "CBM and weight to revenue tons (W/M) for LCL sea freight, and the charge at your rate."),
    ("/dim-weight-calculator/", "dim", "Dimensional weight calculator", "Billable weight for UPS, FedEx and USPS (139 divisor) and international air and express."),
    ("/dot-number-lookup/", "dot", "DOT and MC number lookup", "Find a carrier or broker by USDOT or MC number: name, location, fleet and safety rating."),
    ("/freight-forwarders/", "dir", "Freight forwarder directory", "Major forwarders and logistics companies in 40 countries with their websites, services and office finders."),
    ("/container-loading-calculator/", "load", "Container loading calculator", "The tightest 3D load plan for your cartons and pallets in a 20′ or 40′ container or a truck."),
    ("/landed-cost-calculator/", "landed", "Landed cost calculator", "Duty, import VAT and fees for imports into the US, the EU, the UK and Türkiye."),
    ("/hts-code-lookup/", "hts", "HTS code lookup", "Search the U.S. tariff schedule by product or code and see the duty rate for every line."),
    ("/import-requirements/", "req", "Import requirements by HTS code", "See which agencies, such as FDA, USDA, EPA or CPSC, may need documents or permits for your product."),
    ("/tariff-refund-calculator/", "refund", "IEEPA tariff refund calculator", "Estimate your IEEPA tariff refund with interest and see which CBP refund route applies to your entries."),
    ("/import-duty-calculator/", "duty", "Import duty calculator", "U.S. duty for any HTS code, plus merchandise processing and harbor maintenance fees."),
    ("/ifta-calculator/", "ifta", "IFTA fuel tax calculator", "Fleet MPG, taxable gallons, tax and credits by state and province, with this quarter’s rates."),
    ("/fuel-surcharge-calculator/", "fuel", "Fuel surcharge calculator", "Per-mile surcharge from this week’s EIA diesel price, national or by region."),
]
SOON = []
APP = "https://app.loadandduty.com"  # the LoadAndDuty app: log in and sign-up live there

NAV = [  # short top menu; every tool is also on the home page cards
    ("/import-duty-calculator/", "Duty"), ("/hts-code-lookup/", "HTS codes"), ("/import-requirements/", "Import rules"),
    ("/container-loading-calculator/", "Load plan"), ("/landed-cost-calculator/", "Landed cost"), ("/pricing/", "Pricing"),
    ("/freight-class-calculator/", "Freight class"), ("/dim-weight-calculator/", "Dim weight"), ("/cbm-calculator/", "CBM"),
    ("/dot-number-lookup/", "DOT lookup"), ("/ifta-calculator/", "IFTA"), ("/diesel-prices/", "Diesel"),
    ("/freight-forwarders/", "Forwarders"), ("/guides/", "Guides"),
]


TRANSLATED_HTS = re.compile(r"^/zh/hts/[^/]+/")  # one page per heading; the index page stays in


def thin(path):
    """Kept for visitors, out of the index: short company profiles (the country pages carry the content)
    and the Chinese heading pages (2026-12-17). The Spanish ones went back in on 2026-12-20: they rank for
    real queries such as "fraccion arancelaria" and carry the comparison with the Mexican tariff."""
    return path.startswith("/freight-forwarders/company/") or bool(TRANSLATED_HTS.match(path))


DATASETS = {}  # path -> schema.org Dataset fields (filled in build())


def page(path, title, desc, body, current=""):
    title, desc = seo_len.short_title(title), seo_len.short_desc(desc)
    nav = [(u, t, u) for u, t in NAV]
    links = "".join(f'<a href="{h}"{" aria-current=page" if k == current else ""}>{e(t)}</a>' for h, t, k in nav)
    robots = ('<meta name="robots" content="noindex, follow">\n' if thin(path) else "") if INDEX else '<meta name="robots" content="noindex">\n'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="LoadAndDuty">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#18171C">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
{TAGS}
{seo.script(seo.graph(path, body, SITE, "LoadAndDuty", "Free freight and trade calculators with official data: HTS codes and U.S. import duty, IFTA fuel tax rates, weekly diesel prices, freight class, dimensional weight and CBM.", guides.GUIDES, guides.REVIEWED, DATASETS))}<style>{CSS}</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1543873596510156" crossorigin="anonymous"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="/">{MARK}LoadAndDuty</a>
<nav class="nav" aria-label="Main">{links}</nav>
<div class="auth"><a href="{APP}/login">Log in</a><a class="go" href="{APP}/signup">Start free</a></div>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<div><b>LoadAndDuty</b>Freight, trucking and import calculators built on published rules and official data. Estimates only: the carrier, tax authority or customs makes the final call.</div>
<div><b>Tools</b><ul>{"".join(f'<li><a href="{u}">{e(t)}</a></li>' for u, _, t, _ in TOOLS)}<li><a href="/diesel-prices/">Diesel prices this week</a></li><li><a href="/tariff-changes/">Tariff changes by market</a></li></ul></div>
<div><b>About</b><ul><li><a href="/about/">About and sources</a></li><li><a href="/pricing/">Pricing</a></li><li><a href="/editorial-policy/">Editorial policy</a></li><li><a href="/contact/">Contact</a></li></ul><b style="display:block;margin-top:14px">Legal</b><ul><li><a href="/terms/">Terms of Service</a></li><li><a href="/privacy/">Privacy Policy</a></li><li><a href="/cookies/">Cookie Policy</a></li><li><a href="/dpa/">Data Processing Addendum</a></li><li><a href="/subprocessors/">Sub-processors</a></li></ul></div>
</div>
<div class="wrap" style="margin-top:18px;font-size:13px;opacity:.8">LoadAndDuty is operated by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821). Registered office: 128 City Road, London, EC1V 2NX, United Kingdom.</div>
</footer>
</body>
</html>
"""


def intro(h1, p, crumbs=None):
    c = '<div class="crumbs">' + " / ".join(f'<a href="{u}">{e(t)}</a>' for u, t in crumbs) + "</div>" if crumbs else ""
    return f'<section class="intro">{ROUTE}<div class="wrap">{c}<h1>{e(h1)}</h1><p>{p}</p></div></section>'


def others(cur):
    return '<div class="grid">' + "".join(
        f'<a class="card" href="{u}"><div class="tool-ico">{ICONS[k]}</div><h3>{e(t)}</h3><p class="note" style="margin:0">{e(d)}</p><span class="go">Open</span></a>'
        for u, k, t, d in TOOLS if u != cur) + "</div>"


# ---------------------------------------------------------------- shared JS
JS_BASE = r"""
var U='imp';function num(x){x=String(x||'').replace(/,/g,'').trim();if(x==='')return null;var n=parseFloat(x);return isFinite(n)&&n>=0?n:NaN;}
function fmt(n,d){return n.toLocaleString('en-US',{minimumFractionDigits:d||0,maximumFractionDigits:d||0});}
function units(cb){document.querySelectorAll('.units button').forEach(function(b){b.addEventListener('click',function(){U=b.dataset.u;
document.querySelectorAll('.units button').forEach(function(x){x.setAttribute('aria-pressed',x===b);});
document.querySelectorAll('[data-imp]').forEach(function(el){el.textContent=el.dataset[U];});cb();});});}
var CLASSES=[[1,400],[2,300],[4,250],[6,175],[8,125],[10,100],[12,92.5],[15,85],[22.5,70],[30,65],[35,60],[50,55],[1e9,50]];
function klass(d){for(var i=0;i<CLASSES.length;i++){if(d<CLASSES[i][0])return CLASSES[i][1];}return 50;}
function hit(d){document.querySelectorAll('#scale tbody tr').forEach(function(tr){tr.classList.toggle('hit',d!==null&&+tr.dataset.c===klass(d));});}
"""

SCALE_ROWS = [("Less than 1", 400), ("1 but less than 2", 300), ("2 but less than 4", 250), ("4 but less than 6", 175), ("6 but less than 8", 125),
              ("8 but less than 10", 100), ("10 but less than 12", 92.5), ("12 but less than 15", 85), ("15 but less than 22.5", 70),
              ("22.5 but less than 30", 65), ("30 but less than 35", 60), ("35 but less than 50", 55), ("50 or greater", 50)]


def scale_table():
    rows = "".join(f'<tr data-c="{c}"><td>{i}</td><td>{e(r)}</td><td class="num"><b>{c:g}</b></td></tr>' for i, (r, c) in enumerate(SCALE_ROWS, 1))
    return ('<div class="tablewrap"><table id="scale"><thead><tr><th>Sub</th><th>Density, pounds per cubic foot</th><th class="num">Class</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def unit_toggle(a="Inches and pounds", b="Centimeters and kilograms", first="imp"):
    return (f'<div class="units" role="group" aria-label="Units"><button type="button" data-u="imp" aria-pressed="{str(first == "imp").lower()}">{a}</button>'
            f'<button type="button" data-u="met" aria-pressed="{str(first == "met").lower()}">{b}</button></div>')


def lab(name, imp, met, cls=""):
    return f'<label class="f{(" " + cls) if cls else ""}"><span data-imp="{imp}" data-met="{met}">{imp}</span><input name="{name}" inputmode="decimal" autocomplete="off"></label>'


# ---------------------------------------------------------------- tools
def freight_class():
    url = "/freight-class-calculator/"
    row = (f'<div class="row">{lab("l", "Length (in)", "Length (cm)")}{lab("w", "Width (in)", "Width (cm)")}{lab("h", "Height (in)", "Height (cm)")}'
           f'{lab("wt", "Weight (lb)", "Weight (kg)")}<label class="f">Pieces<input name="q" inputmode="numeric" value="1"></label>'
           '<button type="button" class="del" aria-label="Remove this line">×</button></div>')
    body = intro("Freight class calculator",
                 "Enter the size and weight of each pallet or piece to get the shipment’s density and its LTL freight class on the 13-tier density scale "
                 "that took effect on <b>July 19, 2025</b>.", [("/", "LoadAndDuty"), (url, "Freight class calculator")])
    body += f"""<section><div class="wrap calc">
<div class="panel"><h2>Your shipment</h2><p class="note">Measure each handling unit at its longest, widest and tallest points, including the pallet and any overhang.</p>
{unit_toggle()}
<div class="rows" id="rows">{row}</div>
<button type="button" class="btn ghost add" id="add">Add another line</button>
<template id="tpl">{row}</template></div>
<aside class="result" aria-live="polite"><div class="k">Estimated freight class</div><div class="v" id="cls">–</div><div class="bar"></div>
<dl><dt>Density</dt><dd id="den">–</dd><dt>Total weight</dt><dd id="tw">–</dd><dt>Total volume</dt><dd id="tv">–</dd><dt>Handling units</dt><dd id="tq">–</dd></dl>
<p class="msg" id="msg">Enter length, width, height and weight to see the class.</p></aside>
</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>The 13-tier density scale</h2>
<p class="sub">Since July 19, 2025, NMFC items without special handling, stowability or liability provisions are classed by density alone, on this scale. Classes 50 and 55 were added for very dense freight.</p>
{scale_table()}
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How freight class is worked out</h2>
<ol><li>Multiply length × width × height of each handling unit in inches, then divide by 1,728 to get cubic feet.</li>
<li>Add up the cubic feet and the weight of every unit in the shipment.</li>
<li>Divide total weight in pounds by total cubic feet. That is the density in pounds per cubic foot (PCF).</li>
<li>Find the density on the scale above to read the class.</li></ol>
<p>Example: one pallet 48 × 40 × 50 inches weighing 900 lb is 55.6 cubic feet, so its density is 16.2 PCF and it rates class 70.</p>
<h2>When density is not the whole answer</h2>
<p>About 2,000 NMFC items moved to the density scale in 2025, but items with special handling, stowability or liability characteristics keep their own classes. Hazardous materials, fragile or high-value goods and freight that cannot be stacked may rate higher than their density suggests. The class printed on your bill of lading should come from the item’s NMFC number; a carrier that re-measures and re-weighs the freight can bill a different class.</p>
<p class="note">This calculator gives an estimate for planning and quoting. Sources: NMFTA Docket 2025-1 disposition (13-subprovision density scale) and carrier guidance. Last checked {CHECKED}.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_BASE}
var R=document.getElementById('rows'),T=document.getElementById('tpl');
document.getElementById('add').addEventListener('click',function(){{R.appendChild(T.content.cloneNode(true));wire();R.lastElementChild.querySelector('input').focus();}});
function wire(){{R.querySelectorAll('.del').forEach(function(b){{b.onclick=function(){{if(R.children.length>1){{b.parentNode.remove();go();}}}};}});}}
function go(){{var cf=0,lb=0,q=0,bad=false,any=false;
R.querySelectorAll('.row').forEach(function(r){{var g=function(n){{return num(r.querySelector('[name='+n+']').value);}};
var l=g('l'),w=g('w'),h=g('h'),wt=g('wt'),n=g('q');if(n===null)n=1;
if([l,w,h,wt].every(function(x){{return x===null;}}))return;any=true;
if([l,w,h,wt,n].some(function(x){{return x===null||isNaN(x);}})||l*w*h===0){{bad=true;return;}}
var k=U==='met'?1/2.54:1;cf+=l*k*w*k*h*k/1728*n;lb+=wt*(U==='met'?2.20462:1)*n;q+=n;}});
var $=function(i){{return document.getElementById(i);}};
if(!any||bad||cf===0){{['cls','den','tw','tv','tq'].forEach(function(i){{$(i).textContent='–';}});$('msg').textContent=bad?'Fill in all four measurements on each line you use.':'Enter length, width, height and weight to see the class.';hit(null);return;}}
var d=lb/cf;$('cls').innerHTML='Class '+klass(d);$('den').textContent=fmt(d,2)+' lb/ft³';
$('tw').textContent=fmt(lb,0)+' lb'+(U==='met'?' ('+fmt(lb/2.20462,0)+' kg)':'');$('tv').textContent=fmt(cf,1)+' ft³'+(U==='met'?' ('+fmt(cf*0.0283168,2)+' m³)':'');$('tq').textContent=fmt(q,0);
var nx=null;for(var i=0;i<CLASSES.length;i++){{if(d<CLASSES[i][0]){{nx=CLASSES[i][0];break;}}}}
$('msg').textContent=nx&&nx<1e9?'At '+fmt(nx,1)+' lb/ft³ or more this shipment would drop a class: about '+fmt(Math.ceil(nx*cf-lb),0)+' lb more in the same space, or less volume.':'This is the lowest class on the density scale.';hit(d);}}
units(go);R.addEventListener('input',go);wire();}})();</script>"""
    return url, page(url, "Freight Class Calculator (2025 13-tier density scale) | LoadAndDuty",
                     "Free freight class and density calculator using the NMFC 13-tier density scale in effect since July 19, 2025. Add multiple pallets, inches or centimeters.", body, url)


def pallet():
    url = "/pallet-calculator/"
    f = lambda n, i, m, v="": f'<label class="f"><span data-imp="{i}" data-met="{m}">{i}</span><input name="{n}" inputmode="decimal" autocomplete="off" value="{v}"></label>'
    body = intro("Pallet calculator",
                 "Find how many boxes fit on a pallet, how tall and heavy the loaded pallet will be, and the freight class it rates.",
                 [("/", "LoadAndDuty"), (url, "Pallet calculator")])
    body += f"""<section><div class="wrap calc">
<form class="panel" id="pf" novalidate><h2>Box</h2>{unit_toggle()}
<div class="row r4">{f("bl", "Length (in)", "Length (cm)")}{f("bw", "Width (in)", "Width (cm)")}{f("bh", "Height (in)", "Height (cm)")}{f("bwt", "Weight (lb)", "Weight (kg)")}</div>
<h2 style="margin-top:20px">Pallet</h2>
<div class="row r3">{f("pl", "Length (in)", "Length (cm)", "48")}{f("pw", "Width (in)", "Width (cm)", "40")}{f("ph", "Pallet height (in)", "Pallet height (cm)", "6")}</div>
<div class="row r3" style="margin-top:8px">{f("pwt", "Pallet weight (lb)", "Pallet weight (kg)", "40")}{f("mh", "Max loaded height (in)", "Max loaded height (cm)", "72")}{f("mw", "Max gross weight (lb)", "Max gross weight (kg)", "2500")}</div>
<div class="row r3" style="margin-top:8px"><label class="f">Boxes to ship (optional)<input name="n" inputmode="numeric" autocomplete="off"></label></div>
<p class="note" style="margin-top:12px">Boxes are stacked in columns, all facing the same way, with no overhang. The calculator tries both orientations and keeps the one that fits more.</p></form>
<aside class="result" aria-live="polite"><div class="k">Boxes per pallet</div><div class="v" id="bp">–</div><div class="bar"></div>
<dl><dt>Per layer</dt><dd id="pl">–</dd><dt>Layers</dt><dd id="ly">–</dd><dt>Loaded height</dt><dd id="lh">–</dd><dt>Gross weight</dt><dd id="gw">–</dd><dt>Density</dt><dd id="dn">–</dd><dt>Freight class</dt><dd id="fc">–</dd><dt>Pallets needed</dt><dd id="pn">–</dd></dl>
<p class="msg" id="msg">Enter the box size and weight.</p></aside>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>Common pallet sizes</h2>
<div class="tablewrap"><table><thead><tr><th>Pallet</th><th>Size</th><th>Used for</th></tr></thead><tbody>
<tr><td>GMA / standard US</td><td>48 × 40 in (1,219 × 1,016 mm)</td><td>Most US and Canadian grocery and general freight</td></tr>
<tr><td>Square</td><td>42 × 42 in; 48 × 48 in</td><td>Paint, drums, telecom</td></tr>
<tr><td>EUR / EPAL 1</td><td>1,200 × 800 mm</td><td>Europe</td></tr>
<tr><td>ISO / EUR 2</td><td>1,200 × 1,000 mm</td><td>Europe and Asia, chemicals</td></tr>
<tr><td>Asia</td><td>1,100 × 1,100 mm</td><td>Japan, Korea, Taiwan</td></tr>
</tbody></table></div>
<h2>Height and weight limits</h2>
<p>There is no single legal pallet height. Many LTL carriers and warehouses ask for loaded pallets no taller than 60 to 72 inches so two can be stacked in a trailer, and some charge more for freight over 96 inches. Weight limits depend on the pallet and the carrier; check your carrier’s rules before you build loads.</p>
<p>The class shown uses the loaded pallet’s outside dimensions and gross weight on the 13-tier density scale. For a whole shipment of mixed pallets, use the <a href="/freight-class-calculator/">freight class calculator</a>.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_BASE}
var F=document.getElementById('pf');function v(n){{return num(F.elements[n].value);}}var $=function(i){{return document.getElementById(i);}};
var last='imp';
function conv(){{if(U===last)return;var L=['bl','bw','bh','pl','pw','ph','mh'],W=['bwt','pwt','mw'];
L.forEach(function(n){{var x=v(n);if(x!==null&&!isNaN(x))F.elements[n].value=+(U==='met'?x*2.54:x/2.54).toFixed(1);}});
W.forEach(function(n){{var x=v(n);if(x!==null&&!isNaN(x))F.elements[n].value=+(U==='met'?x/2.20462:x*2.20462).toFixed(1);}});last=U;}}
function clr(m){{['bp','pl','ly','lh','gw','dn','fc','pn'].forEach(function(i){{$(i).textContent='–';}});$('msg').textContent=m;}}
function go(){{conv();var k=U==='met'?1/2.54:1,kw=U==='met'?2.20462:1;
var bl=v('bl'),bw=v('bw'),bh=v('bh'),bwt=v('bwt'),pl=v('pl'),pw=v('pw'),ph=v('ph'),pwt=v('pwt'),mh=v('mh'),mw=v('mw'),n=v('n');
if([bl,bw,bh,bwt].some(function(x){{return x===null;}})){{clr('Enter the box size and weight.');return;}}
if([bl,bw,bh,bwt,pl,pw,ph,pwt,mh,mw].some(function(x){{return x===null||isNaN(x);}})||bl*bw*bh*pl*pw===0){{clr('Check that every field holds a number.');return;}}
var a=Math.floor(pl/bl)*Math.floor(pw/bw),b=Math.floor(pl/bw)*Math.floor(pw/bl),per=Math.max(a,b);
var layers=Math.floor((mh-ph)/bh);if(per<1||layers<1){{clr('The box does not fit on this pallet within the height limit.');return;}}
var byW=bwt>0?Math.floor((mw-pwt)/bwt):Infinity,cnt=Math.min(per*layers,byW);if(cnt<1){{clr('One box is heavier than the weight limit allows.');return;}}
var ly=Math.ceil(cnt/per),h=ph+ly*bh,g=pwt+cnt*bwt,cf=pl*k*pw*k*h*k/1728,d=g*kw/cf;
var lu=U==='met'?' cm':' in',wu=U==='met'?' kg':' lb';
$('bp').textContent=fmt(cnt,0);$('pl').textContent=fmt(per,0);$('ly').textContent=fmt(ly,0);$('lh').textContent=fmt(h,1)+lu;$('gw').textContent=fmt(g,0)+wu;
$('dn').textContent=fmt(d,2)+' lb/ft³';$('fc').textContent='Class '+klass(d);$('pn').textContent=n?fmt(Math.ceil(n/cnt),0):'–';
$('msg').textContent=byW<per*layers?'Weight is the limit here, not height.':'Height is the limit here'+(byW<Infinity?', with '+fmt(mw-g,0)+wu+' of weight to spare.':'.');}}
units(go);F.addEventListener('input',go);go();}})();</script>"""
    return url, page(url, "Pallet Calculator: boxes per pallet, height, weight and class | LoadAndDuty",
                     "Free pallet calculator: how many boxes fit per layer and per pallet on a 48x40 or any pallet, loaded height, gross weight and freight class.", body, url)


CONTAINERS = [("20' standard", 5.90, 2.35, 2.39), ("40' standard", 12.03, 2.35, 2.39), ("40' high cube", 12.03, 2.35, 2.69), ("45' high cube", 13.56, 2.35, 2.69)]


def cbm():
    url = "/cbm-calculator/"
    row = (f'<div class="row">{lab("l", "Length (cm)", "Length (in)")}{lab("w", "Width (cm)", "Width (in)")}{lab("h", "Height (cm)", "Height (in)")}'
           f'{lab("wt", "Weight each (kg)", "Weight each (lb)")}<label class="f">Cartons<input name="q" inputmode="numeric" value="1"></label>'
           '<button type="button" class="del" aria-label="Remove this line">×</button></div>')
    crow = "".join(f'<tr><td>{n}</td><td class="num">{l:.2f} × {w:.2f} × {h:.2f} m</td><td class="num">{l * w * h:.1f} m³</td><td class="num" data-cap="{l * w * h:.3f}">–</td></tr>'
                   for n, l, w, h in CONTAINERS)
    body = intro("CBM calculator",
                 "Work out the cubic meters of a shipment, its chargeable weight for sea and air freight, and how much of a container it fills.",
                 [("/", "LoadAndDuty"), (url, "CBM calculator")])
    body += f"""<section><div class="wrap calc">
<div class="panel"><h2>Cartons</h2>{unit_toggle("Centimeters and kilograms", "Inches and pounds")}
<div class="rows" id="rows">{row}</div><button type="button" class="btn ghost add" id="add">Add another carton size</button><template id="tpl">{row}</template></div>
<aside class="result" aria-live="polite"><div class="k">Total volume</div><div class="v" id="cbm">–</div><div class="bar"></div>
<dl><dt>Cubic feet</dt><dd id="cft">–</dd><dt>Total weight</dt><dd id="kg">–</dd><dt>Cartons</dt><dd id="ct">–</dd>
<dt>Sea freight (LCL) charge basis</dt><dd id="wm">–</dd><dt>Air cargo chargeable weight</dt><dd id="air">–</dd><dt>Express chargeable weight</dt><dd id="exp">–</dd></dl>
<p class="msg" id="msg">Enter carton size, weight and count.</p></aside>
</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>How full a container gets</h2><p class="sub">Typical inside dimensions. Exact sizes vary by shipping line and container age, and boxes rarely use more than 80–90% of the space.</p>
<div class="tablewrap"><table id="cont"><thead><tr><th>Container</th><th class="num">Inside size</th><th class="num">Volume</th><th class="num">Your cargo fills</th></tr></thead><tbody>{crow}</tbody></table></div>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How the numbers are calculated</h2>
<ul><li><b>CBM</b> is length × width × height in meters, times the number of cartons. In centimeters, divide by 1,000,000.</li>
<li><b>Sea freight (LCL)</b> is usually charged per revenue ton, the greater of the volume in cubic meters and the weight in metric tons (1 m³ against 1,000 kg). See the <a href="/revenue-ton-calculator/">revenue ton calculator</a>.</li>
<li><b>Air cargo</b> uses the IATA volume ratio of 6,000 cm³ per kilogram; you pay for the greater of actual and volume weight.</li>
<li><b>Express couriers</b> such as DHL, FedEx and UPS international mostly divide by 5,000 cm³ per kilogram.</li></ul>
<p class="note">Estimates for planning. Your forwarder’s rate sheet decides the ratios and minimums that apply. Last checked {CHECKED}.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_BASE}
U='met';var R=document.getElementById('rows'),T=document.getElementById('tpl');var $=function(i){{return document.getElementById(i);}};
document.querySelectorAll('.units button').forEach(function(b){{b.dataset.u=b.dataset.u==='imp'?'met':'imp';}});
document.getElementById('add').addEventListener('click',function(){{R.appendChild(T.content.cloneNode(true));wire();relabel();}});
function relabel(){{document.querySelectorAll('[data-imp]').forEach(function(el){{el.textContent=U==='met'?el.dataset.imp:el.dataset.met;}});}}
function wire(){{R.querySelectorAll('.del').forEach(function(b){{b.onclick=function(){{if(R.children.length>1){{b.parentNode.remove();go();}}}};}});}}
function go(){{relabel();var m3=0,kg=0,q=0,bad=false,any=false;
R.querySelectorAll('.row').forEach(function(r){{var g=function(n){{return num(r.querySelector('[name='+n+']').value);}};
var l=g('l'),w=g('w'),h=g('h'),wt=g('wt'),n=g('q');if(n===null)n=1;if(wt===null)wt=0;
if([l,w,h].every(function(x){{return x===null;}}))return;any=true;
if([l,w,h,wt,n].some(function(x){{return x===null||isNaN(x);}})){{bad=true;return;}}
var k=U==='met'?0.01:0.0254;m3+=l*k*w*k*h*k*n;kg+=wt*(U==='met'?1:0.453592)*n;q+=n;}});
if(!any||bad||m3===0){{['cbm','cft','kg','ct','wm','air','exp'].forEach(function(i){{$(i).textContent='–';}});$('msg').textContent=bad?'Fill in length, width and height on each line you use.':'Enter carton size, weight and count.';
document.querySelectorAll('#cont [data-cap]').forEach(function(td){{td.textContent='–';}});return;}}
var cm3=m3*1e6;$('cbm').innerHTML=fmt(m3,3)+'<small>m³</small>';$('cft').textContent=fmt(m3*35.3147,1)+' ft³';$('kg').textContent=fmt(kg,1)+' kg ('+fmt(kg*2.20462,0)+' lb)';$('ct').textContent=fmt(q,0);
var rt=Math.max(m3,kg/1000);$('wm').textContent=fmt(rt,3)+' revenue tons'+(kg/1000>m3?' (by weight)':' (by volume)');
$('air').textContent=fmt(Math.max(kg,cm3/6000),1)+' kg';$('exp').textContent=fmt(Math.max(kg,cm3/5000),1)+' kg';
document.querySelectorAll('#cont [data-cap]').forEach(function(td){{var c=+td.dataset.cap,p=m3/c*100;td.textContent=p<=100?fmt(p,1)+'%':fmt(m3/c,1)+' containers';}});
$('msg').textContent='Plan for about 85% of the container volume to be usable.';}}
units(go);R.addEventListener('input',go);wire();go();}})();</script>"""
    return url, page(url, "CBM Calculator: cubic meters, container fill and chargeable weight | LoadAndDuty",
                     "Free CBM calculator for cartons in cm or inches: total cubic meters, cubic feet, LCL revenue tons, air and express chargeable weight, and 20ft/40ft/40HC container fill.", body, url)


def revenue_ton():
    url = "/revenue-ton-calculator/"
    ex = [("2.4 m³, 600 kg", 2.4, 600), ("1.2 m³, 1,850 kg", 1.2, 1850), ("0.6 m³, 240 kg", 0.6, 240), ("3.0 m³, 3,000 kg", 3.0, 3000)]
    erow = "".join(f'<tr><td>{n}</td><td class="num">{v:g}</td><td class="num">{w / 1000:g}</td><td class="num"><b>{max(v, w / 1000):g}</b></td>'
                   f'<td>{"Weight" if w / 1000 > v else "Volume" if v > w / 1000 else "Either"}</td></tr>' for n, v, w in ex)
    body = intro("Revenue ton calculator (W/M)",
                 "Convert CBM and weight to revenue tons, see whether your LCL shipment is charged by weight or by measure, and price it at your rate per W/M.",
                 [("/", "LoadAndDuty"), (url, "Revenue ton calculator")])
    body += f"""<section><div class="wrap calc">
<div class="panel"><h2>Shipment</h2>
<div class="pair"><label class="f">Total volume<input name="vol" inputmode="decimal" autocomplete="off" placeholder="e.g. 2.4"></label>
<label class="f">Volume unit<select name="vu"><option value="1">Cubic meters (CBM)</option><option value="0.0283168">Cubic feet</option></select></label></div>
<div class="pair"><label class="f">Total gross weight<input name="wt" inputmode="decimal" autocomplete="off" placeholder="e.g. 600"></label>
<label class="f">Weight unit<select name="wu"><option value="1">Kilograms</option><option value="0.453592">Pounds</option><option value="1000">Metric tons</option></select></label></div>
<div class="pair"><label class="f">Rate per W/M (optional)<input name="rate" inputmode="decimal" autocomplete="off" placeholder="e.g. 65"></label>
<label class="f">Minimum charge, in revenue tons (optional)<input name="min" inputmode="decimal" autocomplete="off" placeholder="e.g. 1"></label></div>
<p class="note">Use the totals for the whole shipment. To get the volume from carton sizes, use the <a href="/cbm-calculator/">CBM calculator</a>.</p></div>
<aside class="result" aria-live="polite"><div class="k">Revenue tons</div><div class="v" id="rt">–</div><div class="bar"></div>
<dl><dt>Charged by</dt><dd id="by">–</dd><dt>Volume</dt><dd id="v3">–</dd><dt>Weight</dt><dd id="w3">–</dd><dt>Density</dt><dd id="den">–</dd><dt>Freight at your rate</dt><dd id="cost">–</dd></dl>
<p class="msg" id="msg">Enter the total volume and weight.</p></aside>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>What a revenue ton is</h2>
<p>A revenue ton (RT), also written W/M for “weight or measure”, is the unit LCL ocean freight is billed in. The carrier compares the shipment’s volume in cubic meters with its weight in metric tons and charges for whichever number is larger:</p>
<p><b>Revenue tons = the greater of volume (m³) and weight (kg ÷ 1,000)</b></p>
<p>So 1 revenue ton is 1 CBM or 1,000 kg. Cargo lighter than 1,000 kg per cubic meter is charged by volume, which covers most consumer goods; denser cargo such as machinery, tiles or liquids is charged by weight.</p>
<h2>Revenue ton to CBM</h2>
<p>There is no fixed conversion, because the answer depends on which side of the comparison wins:</p>
<ul><li>When the shipment is charged by <b>volume</b>, revenue tons and CBM are the same number: 2.4 CBM is 2.4 RT.</li>
<li>When it is charged by <b>weight</b>, revenue tons equal the metric tons, and the CBM is smaller: 1.2 CBM weighing 1,850 kg is 1.85 RT.</li></ul>
</div>
<div class="tablewrap"><table><thead><tr><th>Shipment</th><th class="num">Volume (m³)</th><th class="num">Weight (t)</th><th class="num">Revenue tons</th><th>Charged by</th></tr></thead><tbody>{erow}</tbody></table></div>
<div class="prose">
<h2>From revenue tons to a freight charge</h2>
<p>Multiply the revenue tons by the rate per W/M on the quote. Most LCL rate sheets also set a minimum, usually 1 revenue ton, so a 0.6 CBM shipment weighing 240 kg is billed as 1 RT. Origin and destination charges are often quoted per W/M as well, each with its own minimum.</p>
<h2>Units to check on the quote</h2>
<ul><li><b>1 CBM</b> is 35.315 cubic feet. <b>1 metric ton</b> is 1,000 kg, or 2,204.6 lb.</li>
<li>Some US tariffs quote a measurement ton of 40 cubic feet (1.133 m³) against a ton of 2,000 lb or 2,240 lb instead. The comparison works the same way, with different units.</li>
<li>The 1 m³ to 1,000 kg ratio is the ocean convention. Air cargo compares 1 m³ with 167 kg, and express couriers with 200 kg, so the same carton can be volume cargo by air and weight cargo by sea.</li></ul>
<p class="note">Estimates for planning. Your forwarder’s rate sheet decides the ratio, the minimum and the surcharges that apply. Last checked {CHECKED}.</p>
<p>More: <a href="/guides/cbm-container-loading/">CBM, revenue tons and how much fits in a container</a> · <a href="/dim-weight-calculator/">Dimensional weight calculator</a></p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_BASE}
var $=function(i){{return document.getElementById(i);}},q=function(n){{return document.querySelector('[name='+n+']');}};
function go(){{var v=num(q('vol').value),w=num(q('wt').value),r=num(q('rate').value),mn=num(q('min').value);
var ids=['rt','by','v3','w3','den','cost'];
if(v===null&&w===null){{ids.forEach(function(i){{$(i).textContent='–';}});$('msg').textContent='Enter the total volume and weight.';return;}}
if([v,w,r,mn].some(function(x){{return x!==null&&isNaN(x);}})||v===null||w===null||v===0){{ids.forEach(function(i){{$(i).textContent='–';}});$('msg').textContent='Enter both the volume and the weight as numbers above zero.';return;}}
var m3=v*parseFloat(q('vu').value),kg=w*parseFloat(q('wu').value),t=kg/1000,rt=Math.max(m3,t),bill=mn!==null&&mn>rt?mn:rt;
$('rt').innerHTML=fmt(rt,3)+'<small>RT</small>';
$('by').textContent=t>m3?'Weight':(m3>t?'Volume (measure)':'Weight and volume are equal');
$('v3').textContent=fmt(m3,3)+' m³ ('+fmt(m3*35.3147,1)+' ft³)';$('w3').textContent=fmt(kg,0)+' kg ('+fmt(t,3)+' t)';
$('den').textContent=fmt(kg/m3,0)+' kg per m³';
$('cost').textContent=r===null?'Enter a rate':fmt(bill*r,2)+' ('+fmt(bill,3)+' RT × '+fmt(r,2)+')';
$('msg').textContent=(bill>rt?'The minimum applies: you are billed for '+fmt(bill,3)+' RT. ':'')+(t>m3?'Dense cargo: above 1,000 kg per m³, weight sets the charge.':'Below 1,000 kg per m³, volume sets the charge.');}}
document.querySelector('.panel').addEventListener('input',go);document.querySelector('.panel').addEventListener('change',go);go();}})();</script>"""
    return url, page(url, "Revenue Ton Calculator: CBM to RT for LCL freight | LoadAndDuty",
                     "Convert CBM and kilograms to revenue tons (W/M), see whether LCL freight is charged by weight or volume, and price it at your rate. With the formula and examples.", body, url)


def dim():
    url = "/dim-weight-calculator/"
    f = lambda n, i, m: f'<label class="f"><span data-imp="{i}" data-met="{m}">{i}</span><input name="{n}" inputmode="decimal" autocomplete="off"></label>'
    body = intro("Dimensional weight calculator",
                 "See the billable weight of a package with UPS, FedEx and USPS, which all divide by 139 for domestic dim pricing since USPS changed on <b>July 12, 2026</b>, "
                 "and with international air and express ratios.", [("/", "LoadAndDuty"), (url, "Dimensional weight calculator")])
    body += f"""<section><div class="wrap calc">
<form class="panel" id="df" novalidate><h2>Package</h2>{unit_toggle()}
<div class="row r4">{f("l", "Length (in)", "Length (cm)")}{f("w", "Width (in)", "Width (cm)")}{f("h", "Height (in)", "Height (cm)")}{f("wt", "Actual weight (lb)", "Actual weight (kg)")}</div>
<p class="note" style="margin-top:12px">US carriers round every fractional inch up to the next whole inch before they calculate, and round weights up to the next pound.</p></form>
<aside class="result" aria-live="polite"><div class="k">UPS and FedEx billable weight</div><div class="v" id="bw">–</div><div class="bar"></div>
<dl><dt>Dimensional weight (÷139)</dt><dd id="dw">–</dd><dt>Actual weight</dt><dd id="aw">–</dd><dt>Measured size</dt><dd id="sz">–</dd></dl>
<p class="msg" id="msg">Enter the package size and weight.</p></aside>
</div></section>
<section style="padding-top:0"><div class="wrap">
<h2>By carrier and service</h2><p class="sub">Billable weight is the greater of actual weight and dimensional weight.</p>
<div class="tablewrap"><table><thead><tr><th>Carrier or mode</th><th class="num">Divisor</th><th class="num">Dimensional weight</th><th class="num">Billable weight</th></tr></thead><tbody id="tb">
<tr data-d="139" data-u="lb"><td>UPS daily rates, FedEx</td><td class="num">139 in³/lb</td><td class="num">–</td><td class="num">–</td></tr>
<tr data-d="166" data-u="lb"><td>UPS retail rates</td><td class="num">166 in³/lb</td><td class="num">–</td><td class="num">–</td></tr>
<tr data-d="139" data-u="lb" data-usps="1"><td>USPS (packages over 1 cubic foot)</td><td class="num">139 in³/lb</td><td class="num">–</td><td class="num">–</td></tr>
<tr data-d="5000" data-u="kg"><td>International express</td><td class="num">5,000 cm³/kg</td><td class="num">–</td><td class="num">–</td></tr>
<tr data-d="6000" data-u="kg"><td>Air cargo (IATA)</td><td class="num">6,000 cm³/kg</td><td class="num">–</td><td class="num">–</td></tr>
</tbody></table></div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>The FedEx and UPS dimensional weight formula</h2>
<p>Multiply length × width × height in inches, rounding each side up to the next whole inch, and divide by 139. Round the result up to the next pound. The carrier bills whichever is greater: that number or the actual weight.</p>
<p><b>Example:</b> an 18 × 14 × 12 inch box is 3,024 cubic inches. 3,024 ÷ 139 = 21.8, so the dimensional weight is 22 lb. If the box weighs 9 lb, you pay for 22 lb; if it weighs 25 lb, you pay for 25 lb.</p>
<p>In centimeters, international express divides cubic centimeters by 5,000 and air cargo by 6,000, giving kilograms: a 45 × 35 × 30 cm box is 47,250 cm³, or 9.5 kg at 5,000.</p>
<h2>What changed in 2026</h2>
<p>On July 12, 2026 USPS lowered its dimensional weight divisor from 166 to 139 for Priority Mail Express, Priority Mail, Ground Advantage and Parcel Select packages larger than one cubic foot (1,728 cubic inches), and began rounding fractional inches up. That matches UPS daily rates and FedEx, which have used 139 since 2017. The same box now bills about 19% heavier at USPS than before.</p>
<h2>How to lower dimensional weight</h2>
<ul><li>Use the smallest box that protects the item; every inch counts on all three sides.</li>
<li>Measure after packing, at the widest bulge, and round up as the carrier will.</li>
<li>For dense, heavy items the actual weight usually wins, so box size matters less.</li></ul>
<p>Carrier pages with each carrier's own rules: <a href="/dim-weight-calculator/fedex/">FedEx</a> · <a href="/dim-weight-calculator/ups/">UPS</a> · <a href="/dim-weight-calculator/usps/">USPS</a> · <a href="/dim-weight-calculator/dhl/">DHL Express</a></p>
<p class="note">Divisors as published by the carriers for US domestic service; negotiated contracts may use other divisors. Last checked {CHECKED}.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_BASE}
var F=document.getElementById('df');function v(n){{return num(F.elements[n].value);}}var $=function(i){{return document.getElementById(i);}};
function go(){{var l=v('l'),w=v('w'),h=v('h'),wt=v('wt');var rows=document.querySelectorAll('#tb tr');
if([l,w,h,wt].some(function(x){{return x===null||isNaN(x);}})){{['bw','dw','aw','sz'].forEach(function(i){{$(i).textContent='–';}});rows.forEach(function(r){{r.cells[2].textContent='–';r.cells[3].textContent='–';}});
$('msg').textContent='Enter the package size and weight.';return;}}
var li=U==='met'?[l/2.54,w/2.54,h/2.54]:[l,w,h],lb=U==='met'?wt*2.20462:wt;var ri=li.map(Math.ceil),cin=ri[0]*ri[1]*ri[2];
var cm=U==='met'?[l,w,h]:[l*2.54,w*2.54,h*2.54],ccm=cm[0]*cm[1]*cm[2],kg=U==='met'?wt:wt*0.453592;
var dw=Math.ceil(cin/139),act=Math.ceil(lb);$('bw').innerHTML=fmt(Math.max(dw,act),0)+'<small>lb</small>';$('dw').textContent=fmt(dw,0)+' lb';$('aw').textContent=fmt(act,0)+' lb';$('sz').textContent=ri.join(' × ')+' in';
rows.forEach(function(r){{var d=+r.dataset.d,dwt,bill;if(r.dataset.u==='lb'){{dwt=Math.ceil(cin/d);if(r.dataset.usps&&cin<=1728){{r.cells[2].textContent='Not applied';r.cells[3].textContent=fmt(act,0)+' lb';return;}}
bill=Math.max(dwt,act);r.cells[2].textContent=fmt(dwt,0)+' lb';r.cells[3].textContent=fmt(bill,0)+' lb';}}
else{{dwt=Math.ceil(ccm/d*2)/2;bill=Math.max(dwt,Math.ceil(kg*2)/2);r.cells[2].textContent=fmt(dwt,1)+' kg';r.cells[3].textContent=fmt(bill,1)+' kg';}}}});
$('msg').textContent=dw>act?'Size, not weight, sets the price: dimensional weight is '+fmt(dw-act,0)+' lb more than the actual weight.':'Actual weight sets the price for this package.';}}
units(go);F.addEventListener('input',go);go();}})();</script>"""
    return url, page(url, "Dimensional Weight Calculator 2026 (UPS, FedEx, USPS 139) | LoadAndDuty",
                     "Free DIM weight calculator with 2026 divisors: UPS and FedEx 139, USPS 139 since July 12, 2026, UPS retail 166, international express 5,000 and air cargo 6,000.", body, url)


def datasets():
    """schema.org Dataset descriptions for the main data pages, dated from the data files themselves."""
    data = SRC.parent / "data"
    def load(f):
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    dz = load(data / "diesel" / "state.json")
    qs = sorted((data / "ifta").glob("*.json"))
    iq = load(qs[-1]) if qs else {}
    hm = load(SRC.parent / "hts" / "meta.json")
    if dz:
        DATASETS["/diesel-prices/"] = {
            "name": "Weekly U.S. retail on-highway diesel prices by region",
            "description": "Weekly average retail on-highway diesel prices for the United States and its PADD regions, from the U.S. Energy Information Administration, kept as a weekly history for fuel surcharge calculations.",
            "sources": [diesel.SOURCE], "license": seo.PD_US, "spatialCoverage": "United States", "dateModified": dz.get("latest", ""),
            "keywords": ["diesel prices", "EIA", "on-highway diesel", "fuel surcharge"], "variableMeasured": ["Diesel price (USD per gallon)"]}
    if iq:
        DATASETS["/ifta-fuel-tax-rates/"] = {
            "name": f"IFTA fuel tax rates by jurisdiction, {iq.get('quarter', '')}",
            "description": "Quarterly International Fuel Tax Agreement (IFTA) tax rates for diesel and gasoline in every U.S. state and Canadian province, with surcharges, from the IFTA-105 rate sheet published by New York State.",
            "sources": [iq["source"]] if iq.get("source") else [], "spatialCoverage": "United States and Canada",
            "temporalCoverage": iq.get("period", ""), "version": iq.get("quarter", ""),
            "keywords": ["IFTA rates", "fuel tax", "IFTA-105", "diesel tax by state"]}
    if hm:
        DATASETS["/hts-code-lookup/"] = {
            "name": "Harmonized Tariff Schedule of the United States: codes and duty rates",
            "description": "The Harmonized Tariff Schedule of the United States published by the U.S. International Trade Commission: every heading and statistical line with its description and general, special and Column 2 duty rates, searchable by keyword or code.",
            "sources": ["https://hts.usitc.gov/"], "license": seo.PD_US, "spatialCoverage": "United States", "version": str(hm.get("release", "")),
            "keywords": ["HTS code", "tariff schedule", "import duty", "USITC"]}


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(SRC / "assets", DIST / "assets")
    for f in (SRC / "static").glob("*"):
        shutil.copy(f, DIST / f.name)
    shutil.copy(SRC / "static" / ".htaccess", DIST / ".htaccess")
    datasets()
    pages = dict([freight_class(), pallet(), cbm(), revenue_ton(), dim()])
    dz = diesel.build(pages, page, intro, others, SRC.parent / "data", CHECKED)
    cz = carriers.build(pages, page, intro, others, SRC.parent, DIST, CHECKED)
    forwarders.build(pages, page, intro, others)
    ifta.build(pages, page, intro, others, SRC.parent / "data" / "ifta")
    cpsc = pga.build(pages, page, intro, SRC.parent / "data")
    hts.build(pages, page, intro, others, SRC.parent / "hts", DIST, cpsc, uk_compare.load(SRC.parent / "data"),
              world_compare.load(SRC.parent / "data"))
    zh.build(pages, page, intro, SRC.parent / "hts", world_compare.load(SRC.parent / "data").get("cn"), SITE)
    es.build(pages, page, intro, SRC.parent / "hts", world_compare.load(SRC.parent / "data").get("mx"), SITE)
    products.build(pages, page, intro, SRC.parent / "hts", SRC.parent / "data")
    # Tariff files re-shaped from official sources, read by app.loadandduty.com
    if (SRC.parent / "data" / "status.json").exists():  # feed status, read by app.loadandduty.com
        (DIST / "data").mkdir(parents=True, exist_ok=True)
        shutil.copy(SRC.parent / "data" / "status.json", DIST / "data" / "status.json")
    for key in ("tr", "eu", "ca", "uk", "jp", "cn", "vn", "mx", "kr", "br", "gcc", "za", "nz", "no", "lk", "ch", "ua", "eac", "my"):
        f = SRC.parent / "data" / f"{key}-tariff" / "headings.json"
        if f.exists():
            (DIST / "data" / key).mkdir(parents=True, exist_ok=True)
            shutil.copy(f, DIST / "data" / key / "headings.json")
            if (f.parent / "changes.json").exists():
                shutil.copy(f.parent / "changes.json", DIST / "data" / key / "changes.json")
    guides.build(pages, page, intro, others)
    feed = changes.build(pages, page, intro, SRC.parent / "data", SITE)
    (DIST / "tariff-changes").mkdir(parents=True, exist_ok=True)
    (DIST / "tariff-changes" / "feed.xml").write_text(feed, encoding="utf-8")
    refund.build(pages, page, intro, others)
    free_tools.container(pages, page, intro, others, CHECKED)
    free_tools.landed(pages, page, intro, others, CHECKED)
    free_tools.pricing(pages, page, intro, others, CHECKED)

    cards = "".join(f'<a class="card" href="{u}"><div class="tool-ico">{ICONS[k]}</div><h3>{e(t)}</h3><p>{e(d)}</p></a>' for u, k, t, d in TOOLS)
    soon = "".join(f"<li>{e(s)}</li>" for s in SOON)
    body = (f'<section class="intro ask-hero">{ROUTE}<div class="wrap"><h1>Find the HS code for any product</h1>'
            '<p>Describe it in plain words and get the matching tariff codes with duty rates for the U.S., the EU, the U.K. and more. '
            'Free, no account needed.</p>' + free_tools.ask_box() + '</div></section><div class="wrap"><div id="askout" aria-live="polite"></div></div>')
    body += f"""<section style="padding-top:0"><div class="wrap"><h2 class="tools-h">Freight and customs calculators</h2><div class="hero-tools">{cards}</div></div></section>
{f'<section style="padding-bottom:0"><div class="wrap"><a class="card" href="/diesel-prices/" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap"><div><div class="note">U.S. diesel, week of {dz["week"]}</div><div style="font-size:30px;font-weight:800">${dz["price"]:.3f}<span class="note"> per gallon</span></div></div><span class="go" style="margin:0 0 0 auto">See prices by region</span></a></div></section>' if dz else ""}
<section><div class="wrap"><div class="notice"><p><b>Freight class changed on July 19, 2025.</b> About 2,000 NMFC items moved to a 13-tier density scale, and classes 50 and 55 now exist for very dense freight. Calculators built before then can put dense shipments in class 60 when they now rate 55 or 50. <a href="/freight-class-calculator/">Check your class</a>.</p></div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>Guides</h2><ul>{"".join(f'<li><a href="/guides/{g["slug"]}/">{e(g["title"])}</a></li>' for g in guides.GUIDES)}</ul>
{f'<h2>Coming next</h2><ul>{soon}</ul>' if soon else ''}
<h2>How LoadAndDuty works</h2>
<p>Every calculator states the rule it follows, where the rule comes from and when it was last checked. Results are estimates for planning and quoting; the carrier, the tax authority or customs makes the final decision on your shipment.</p>
</div></div></section>""" + free_tools.ASK_JS
    pages["/"] = page("/", "LoadAndDuty: free HS code finder, load planner and landed cost",
                      "Free freight and customs tools kept current: freight class, dim weight, CBM, IFTA fuel tax, HTS codes and U.S. import duty, DOT lookup and diesel prices.", body)

    about = intro("About and sources", "What LoadAndDuty is, where its rules come from and what it can’t tell you.", [("/", "LoadAndDuty"), ("/about/", "About")])
    about += f"""<section><div class="wrap"><div class="prose">
<p>LoadAndDuty is an independent site of freight, trucking and import calculators. It is not affiliated with NMFTA, any carrier or any government agency.</p>
<h2>Sources</h2>
<ul><li><b>Freight class:</b> the 13-subprovision density scale adopted in NMFTA Docket 2025-1, effective July 19, 2025. We do not publish NMFC item numbers, which are licensed by NMFTA.</li>
<li><b>Dimensional weight:</b> divisors published by UPS, FedEx and USPS, including the USPS change to 139 on July 12, 2026; IATA’s 6,000 cm³/kg ratio for air cargo.</li>
<li><b>Diesel prices:</b> the U.S. Energy Information Administration’s weekly retail on-highway diesel prices, collected automatically every week.</li>
<li><b>Containers:</b> typical inside dimensions of ISO containers; exact sizes vary by line.</li>
<li><b>U.S. tariff (HTS) pages:</b> the Harmonized Tariff Schedule published by the U.S. International Trade Commission, which is in the public domain. Every heading page shows the HTS release it was built from.</li>
<li><b>Other countries’ tariffs:</b> each country’s own published customs tariff, such as Mexico’s LIGIE on the Spanish pages. The source is named on each comparison.</li>
<li><b>IFTA fuel tax rates:</b> the quarterly IFTA-105 rate sheets published by the New York State Department of Taxation and Finance.</li>
<li><b>Carrier and forwarder listings:</b> the Federal Motor Carrier Safety Administration’s Company Census File for U.S. carriers, and public company information for freight forwarders. Nobody pays to be listed.</li></ul>
<p>Rules were last checked on {CHECKED}.</p>
<h2>What it can’t tell you</h2>
<p>Results are estimates. Your carrier, your forwarder’s rate sheet, the tax authority or customs decides what you pay. Always check before you ship or sign.</p>
<h2>Who runs LoadAndDuty</h2>
<p>LoadAndDuty is published by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821) that builds data tools under the name Zync AI Labs. The site is edited by Sahir Gür. Alongside the free tools and tariff pages here, the same team builds the <a href="https://app.loadandduty.com/">LoadAndDuty app</a> for customs brokers and forwarders.</p>
<h2>How pages are made and kept current</h2>
<p>The tariff, diesel and fuel-tax pages are generated directly from the official files, so a rate on the site is the rate in the source. Automated jobs check each source on its own schedule, from weekly for diesel prices to each new HTS release, and keep the earlier versions so changes can be shown. If a file’s layout changes or records disappear, nothing is published until a person has checked it. The calculators and guides are written from the published rules named above and are reviewed when those rules change.</p>
<p>The website is free and paid for by advertising; advertisers have no say in what is published. The <a href="/editorial-policy/">editorial policy</a> explains how listings, updates and corrections work.</p>
<h2>Corrections</h2><p>If you spot an error, email <a href="mailto:info@loadandduty.com">info@loadandduty.com</a> with the page address and, if you can, a link to the official source. Confirmed errors are fixed, usually within the week.</p>
</div></div></section>"""
    pages["/about/"] = page("/about/", "About and sources | LoadAndDuty", "Where LoadAndDuty’s rules come from and how they are kept current.", about, "/about/")
    legal.build(pages, page, intro)
    dim_carriers.build(pages, page, intro, others, unit_toggle, JS_BASE, CHECKED)

    # ---- trust pages
    contact = intro("Contact", "How to reach the people behind LoadAndDuty.", [("/", "LoadAndDuty"), ("/contact/", "Contact")])
    contact += """<section><div class="wrap prose">
<p>LoadAndDuty is an independent site published by ZAL Enterprise Ltd (Zync AI Labs) and edited by Sahir Gür (<a href="https://sahirgur.com/">sahirgur.com</a>). It is not affiliated with any government agency.</p>
<h2>Email</h2><p><a href="mailto:info@loadandduty.com">info@loadandduty.com</a>. We read every message and usually reply within two working days.</p>
<h2>Corrections</h2><p>If a number, rule or link on the site is wrong or out of date, please tell us the page address and what you found, with a link to the official source if you have one. We check every report against the source and fix confirmed errors, usually the same week.</p>
<h2>What we cannot help with</h2><p>We cannot give advice on individual cases, file applications or contact agencies on your behalf. For that, please speak to a qualified professional.</p>
<h2>Company details</h2>
<p>LoadAndDuty is operated by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821). Registered office: 128 City Road, London, EC1V 2NX, United Kingdom.</p>
</div></section>"""
    pages["/contact/"] = page("/contact/", "Contact LoadAndDuty: email and corrections", "How to contact LoadAndDuty, report a correction or an out-of-date rate, and the company details of the publisher.", contact)
    ed = intro("Editorial policy", "How LoadAndDuty collects, checks and updates the information it publishes.", [("/", "LoadAndDuty"), ("/editorial-policy/", "Editorial policy")])
    ed += """<section><div class="wrap prose">
<h2>What we publish</h2><p>Free calculators and data tools for freight, fuel tax and U.S. customs, and guides that explain the rules behind them.</p>
<h2>Where the information comes from</h2><p>Rules and figures come from the agencies and organisations that set them: the U.S. International Trade Commission (tariff schedule), U.S. Customs and Border Protection (fees), FMCSA (carrier data), the U.S. Energy Information Administration (diesel prices), IFTA member jurisdictions (fuel tax rates) and carriers’ published tariffs. Each page names its source and links to it. When sources disagree, we follow the official one and say so.</p>
<h2>How it is kept current</h2><p>Data feeds are refreshed automatically: diesel prices and carrier data weekly, IFTA rates when each quarter is published, and the tariff schedule whenever USITC publishes a revision. Each update is checked automatically for missing or implausible values before it goes live, and failed checks leave the previous data in place. Pages that explain rules show the date they were last reviewed.</p>
<h2>Independence</h2><p>The site is funded by advertising. Advertisers and companies mentioned on the site have no say over what we publish, nobody pays to be listed, and we do not accept payment for links or reviews.</p>
<h2 id="directory">Freight forwarder directory: how companies are listed</h2>
<p>The <a href="/freight-forwarders/">freight forwarder directory</a> aims to cover logistics companies in every country, without excluding any country or region. Coverage grows country by country.</p>
<ul><li><b>Verifiable:</b> a company is listed only if it has an official website that we can open and check, and its name, headquarters country and services can be confirmed from public sources.</li>
<li><b>Editorial choice:</b> we choose which companies to list, starting with international networks and the leading companies in each country. Suggestions are welcome, but a suggestion does not guarantee a listing.</li>
<li><b>Free and independent:</b> nobody pays to be listed or to be placed higher, and we do not accept listings in exchange for links.</li>
<li><b>Plain links:</b> we link to a company’s own website and office finder, without tracking or referral parameters.</li>
<li><b>Checked regularly:</b> every link is re-checked automatically each month; companies whose sites stop working are reviewed and may be removed.</li></ul>
<p>A listing is not a recommendation or a guarantee. Shippers are responsible for checking a provider themselves and for following the trade, customs and sanctions rules that apply to their shipment.</p>
<h2>Corrections</h2><p>We fix confirmed errors as soon as we can and do not hide them. To report one, see the <a href="/contact/">contact page</a>.</p>
<h2>Not professional advice</h2><p>Everything on the site is general information to help you understand official data and rules. It is not legal, tax or professional advice for your situation.</p>
</div></section>"""
    pages["/editorial-policy/"] = page("/editorial-policy/", "Editorial policy | LoadAndDuty", "How LoadAndDuty collects, checks, updates and corrects its information.", ed)
    pages["/404.html"] = page("/404.html", "Page not found | LoadAndDuty", "Page not found.", intro("Page not found", 'Try the <a href="/">home page</a>.'))

    for path, content in pages.items():
        out = DIST / "404.html" if path == "/404.html" else DIST / path.strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")
    urls = [p for p in pages if p != "/404.html" and not thin(p)]
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text("User-agent: *\n" + ("Allow: /\n" if INDEX else "Disallow: /\n") + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"pages: {len(pages)}")


if __name__ == "__main__":
    build()

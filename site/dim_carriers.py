"""Carrier dimensional weight pages: FedEx, UPS, USPS and DHL Express, each with its own rules and a calculator."""
import json
from html import escape as e
import tool_notes

STORY = {"fedex": tool_notes.FEDEX, "ups": tool_notes.UPS}

CARRIERS = {
    "fedex": {
        "name": "FedEx", "title": "FedEx Dimensional Weight Calculator and Formula (2026)",
        "desc": "FedEx dimensional weight calculator: length × width × height ÷ 139 in inches (÷ 5,000 in centimeters), each side rounded up to the next whole inch. See your FedEx billable weight.",
        "lede": "FedEx bills the greater of actual weight and dimensional weight. In inches it divides by 139; in centimeters by 5,000. Each side is rounded up to the next whole inch or centimeter first.",
        "options": [("FedEx Ground, Express (US)", 139, "lb", 0), ("FedEx International (cm, kg)", 5000, "kg", 0)],
        "rules": [
            "<b>Divisor:</b> 139 cubic inches per pound for US shipments, which FedEx has used since January 2017; 5,000 cubic centimeters per kilogram for metric shipments.",
            "<b>Rounding:</b> FedEx rounds each side up to the next whole inch (or centimeter) before multiplying, then rounds the result up to the next whole pound (or kilogram).",
            "<b>Which weight you pay:</b> the greater of the dimensional weight and the actual weight, applied to every package regardless of size.",
            "<b>Contracts:</b> negotiated FedEx agreements can use a higher divisor (for example 166 or 194), which lowers the dimensional weight.",
        ],
        "example": "A 20 × 16 × 12 inch box is 3,840 cubic inches. 3,840 ÷ 139 = 27.6, so FedEx bills 28 lb unless the box weighs more.",
        "faq": [("What is the FedEx dimensional weight divisor in 2026?", "139 for shipments measured in inches and pounds, and 5,000 for shipments measured in centimeters and kilograms."),
                ("Does FedEx round dimensions up?", "Yes. Each side is rounded up to the next whole inch before the volume is divided, and the result is rounded up to the next pound."),
                ("Does FedEx apply dimensional weight to small boxes?", "Yes. FedEx applies it to every package; there is no minimum size.")],
    },
    "ups": {
        "name": "UPS", "title": "UPS Dimensional Weight Calculator: Daily (139) and Retail (166) Rates",
        "desc": "UPS dimensional weight calculator for 2026: length × width × height ÷ 139 for daily rates or ÷ 166 for retail rates at The UPS Store. Find your UPS billable weight.",
        "lede": "UPS bills the greater of actual weight and dimensional weight. Accounts with daily rates divide by 139; retail rates, such as at The UPS Store, divide by 166.",
        "options": [("UPS daily rates", 139, "lb", 0), ("UPS retail rates", 166, "lb", 0), ("UPS international (cm, kg)", 5000, "kg", 0)],
        "rules": [
            "<b>Daily rates:</b> 139 cubic inches per pound, for business accounts that ship regularly.",
            "<b>Retail rates:</b> 166 cubic inches per pound, for packages shipped at The UPS Store and other retail counters.",
            "<b>Rounding:</b> each side is rounded to the next whole inch, and the dimensional weight is rounded up to the next pound.",
            "<b>Large packages:</b> size limits, extra charges and minimum billable weights are in the table below.",
        ],
        "example": "An 18 × 14 × 12 inch box is 3,024 cubic inches: 22 lb at daily rates (÷ 139) and 19 lb at retail rates (÷ 166).",
        "faq": [("What is the UPS dimensional weight divisor?", "139 for daily rates and 166 for retail rates. International shipments measured in centimeters use 5,000."),
                ("Why does The UPS Store charge a lower dimensional weight?", "Retail rates use the larger divisor 166, which gives a lower dimensional weight than the 139 used for daily rates, although retail prices per pound are higher."),
                ("Does UPS charge dimensional weight on every package?", "Yes. UPS compares dimensional and actual weight on all packages and bills the greater.")],
    },
    "usps": {
        "name": "USPS", "title": "USPS Dimensional Weight Calculator (139 Divisor Since July 12, 2026)",
        "desc": "USPS dimensional weight calculator with the July 12, 2026 rules: packages over 1 cubic foot are billed at length × width × height ÷ 139, fractional inches rounded up.",
        "lede": "Since July 12, 2026, USPS divides by 139 instead of 166 and rounds every fractional inch up. Dimensional weight only applies to packages larger than one cubic foot (1,728 cubic inches).",
        "options": [("USPS since July 12, 2026", 139, "lb", 1728), ("USPS before July 12, 2026", 166, "lb", 1728)],
        "rules": [
            "<b>Services:</b> Priority Mail Express, Priority Mail, USPS Ground Advantage and Parcel Select.",
            "<b>Threshold:</b> only packages larger than 1,728 cubic inches (one cubic foot) are billed by dimensional weight; smaller packages pay by actual weight.",
            "<b>Divisor:</b> 139 cubic inches per pound since July 12, 2026 (166 before), the same as UPS daily rates and FedEx.",
            "<b>Rounding:</b> every fractional inch is rounded up to the next whole inch, and the dimensional weight up to the next pound.",
            "<b>Not affected:</b> Flat Rate boxes and envelopes are priced by the box, not by weight.",
        ],
        "example": "A 16 × 14 × 10 inch box is 2,240 cubic inches. Before July 12, 2026 it billed at 14 lb (÷ 166); now it bills at 17 lb (÷ 139), unless it weighs more.",
        "faq": [("What is the USPS dimensional weight divisor in 2026?", "139, since July 12, 2026. It was 166 before."),
                ("When does USPS charge dimensional weight?", "Only when the package is larger than one cubic foot (1,728 cubic inches). Smaller packages pay by actual weight."),
                ("How does USPS round package dimensions now?", "Since July 12, 2026 every fractional inch is rounded up, so a 15.2 inch side counts as 16 inches.")],
    },
    "dhl": {
        "name": "DHL Express", "title": "DHL Express Volumetric Weight Calculator (5,000 Divisor)",
        "desc": "DHL Express volumetric weight calculator: length × width × height in cm ÷ 5,000, or in inches ÷ 139. See whether DHL bills your shipment by size or by weight.",
        "lede": "DHL Express bills the greater of actual weight and volumetric weight: length × width × height in centimeters divided by 5,000, which is about the same as inches divided by 139.",
        "options": [("DHL Express (cm, kg)", 5000, "kg", 0), ("DHL Express (inches, lb)", 139, "lb", 0)],
        "rules": [
            "<b>Divisor:</b> 5,000 cubic centimeters per kilogram, the standard for international express services.",
            "<b>Rounding:</b> volumetric and actual weights are rounded up to the next half kilogram.",
            "<b>Pallets and freight:</b> DHL Global Forwarding air freight uses the IATA ratio of 6,000 cubic centimeters per kilogram instead.",
        ],
        "example": "A 50 × 40 × 30 cm box is 60,000 cm³. 60,000 ÷ 5,000 = 12 kg, so DHL Express bills 12 kg unless the box weighs more.",
        "faq": [("What is the DHL Express volumetric divisor?", "5,000 cubic centimeters per kilogram. In inches it is equivalent to about 139 cubic inches per pound."),
                ("Is DHL air freight calculated the same way?", "No. Air freight forwarded by DHL Global Forwarding uses the IATA ratio of 6,000 cm³ per kilogram, which gives a lower chargeable weight."),
                ("Does DHL round volumetric weight?", "Yes, up to the next half kilogram.")],
    },
}


def build(pages, page, intro, others, unit_toggle, js_base, checked):
    links = " · ".join(f'<a href="/dim-weight-calculator/{k}/">{e(c["name"])}</a>' for k, c in CARRIERS.items())
    for key, c in CARRIERS.items():
        url = f"/dim-weight-calculator/{key}/"
        f = lambda n, i, m: f'<label class="f"><span data-imp="{i}" data-met="{m}">{i}</span><input name="{n}" inputmode="decimal" autocomplete="off"></label>'  # noqa: E731
        opts = "".join(f'<option value="{i}">{e(o[0])}</option>' for i, o in enumerate(c["options"]))
        faq_html = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in c["faq"])
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}
        body = intro(f"{c['name']} dimensional weight calculator", c["lede"],
                     [("/", "LoadAndDuty"), ("/dim-weight-calculator/", "Dimensional weight"), (url, c["name"])])
        body += f"""<section><div class="wrap calc">
<form class="panel" id="df" novalidate><h2>Package</h2>{unit_toggle()}
<label class="f" style="margin:10px 0">Rate or service<select name="svc">{opts}</select></label>
<div class="row r4">{f("l", "Length (in)", "Length (cm)")}{f("w", "Width (in)", "Width (cm)")}{f("h", "Height (in)", "Height (cm)")}{f("wt", "Actual weight (lb)", "Actual weight (kg)")}</div></form>
<aside class="result" aria-live="polite"><div class="k">{e(c['name'])} billable weight</div><div class="v" id="bw">–</div><div class="bar"></div>
<dl><dt>Dimensional weight</dt><dd id="dw">–</dd><dt>Actual weight</dt><dd id="aw">–</dd><dt>Measured size</dt><dd id="sz">–</dd></dl>
<p class="msg" id="msg">Enter the package size and weight.</p></aside></div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>{e(c['name'])} dimensional weight rules</h2><ul>{"".join(f"<li>{r}</li>" for r in c["rules"])}</ul>
<h2>Example</h2><p>{e(c['example'])}</p>
{STORY.get(key, '')}
<h2>Questions</h2>{faq_html}
<p>Other carriers: {links} · <a href="/dim-weight-calculator/">compare all carriers</a></p>
<p class="note">Rules as published by {e(c['name'])}; negotiated contracts may use other divisors. Last checked {checked}.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script type="application/ld+json">{json.dumps(ld)}</script>
<script>(function(){{{js_base}
var O={json.dumps([[o[1], o[2], o[3]] for o in c["options"]])};
var F=document.getElementById('df');function v(n){{return num(F.elements[n].value);}}var $=function(i){{return document.getElementById(i);}};
function go(){{var l=v('l'),w=v('w'),h=v('h'),wt=v('wt'),o=O[+F.svc.value];
if([l,w,h,wt].some(function(x){{return x===null||isNaN(x);}})){{['bw','dw','aw','sz'].forEach(function(i){{$(i).textContent='–';}});$('msg').textContent='Enter the package size and weight.';return;}}
if(o[1]==='lb'){{var li=U==='met'?[l/2.54,w/2.54,h/2.54]:[l,w,h],lb=U==='met'?wt*2.20462:wt,ri=li.map(Math.ceil),cin=ri[0]*ri[1]*ri[2],act=Math.ceil(lb);
 $('sz').textContent=ri.join(' × ')+' in · '+fmt(cin,0)+' in³';$('aw').textContent=fmt(act,0)+' lb';
 if(o[2]&&cin<=o[2]){{$('dw').textContent='Not applied (1 cubic foot or less)';$('bw').innerHTML=fmt(act,0)+'<small>lb</small>';$('msg').textContent='Packages of 1,728 cubic inches or less pay by actual weight.';return;}}
 var dw=Math.ceil(cin/o[0]);$('dw').textContent=fmt(dw,0)+' lb (÷'+o[0]+')';$('bw').innerHTML=fmt(Math.max(dw,act),0)+'<small>lb</small>';
 $('msg').textContent=dw>act?'Size sets the price: dimensional weight is '+fmt(dw-act,0)+' lb more than the actual weight.':'Actual weight sets the price for this package.';}}
else{{var cm=U==='met'?[l,w,h]:[l*2.54,w*2.54,h*2.54],rc=cm.map(Math.ceil),ccm=rc[0]*rc[1]*rc[2],kg=U==='met'?wt:wt*0.453592,ak=Math.ceil(kg*2)/2,dk=Math.ceil(ccm/o[0]*2)/2;
 $('sz').textContent=rc.join(' × ')+' cm · '+fmt(ccm,0)+' cm³';$('aw').textContent=fmt(ak,1)+' kg';$('dw').textContent=fmt(dk,1)+' kg (÷'+fmt(o[0],0)+')';$('bw').innerHTML=fmt(Math.max(dk,ak),1)+'<small>kg</small>';
 $('msg').textContent=dk>ak?'Size sets the price: volumetric weight is '+fmt(dk-ak,1)+' kg more than the actual weight.':'Actual weight sets the price for this package.';}}}}
units(go);F.addEventListener('input',go);F.svc.addEventListener('change',go);go();}})();</script>"""
        pages[url] = page(url, f"{c['title']} | LoadAndDuty", c["desc"], body, url)
    return links

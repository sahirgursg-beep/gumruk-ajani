"""Import requirements by HTS code: other U.S. agencies (PGAs) that may need documents, permits or data.

Two kinds of information, kept apart on the page:
  * CPSC flags (CP1 / CP2) per 10-digit HTS code, from CPSC's published eFiling list (data/pga/cpsc.json).
  * Agency rules by chapter, heading or subheading (RULES below), written from each agency's own guidance.
    Most agencies do not publish a public code-by-code list, so these say "may apply" and point to the agency.
Reviewed 2026-12-02.
"""
import json
from html import escape as e
from pathlib import Path

URL = "/import-requirements/"
REVIEWED = "2026-12-02"

# (prefixes, agency, what, link). A prefix is a chapter (2 digits), heading (4) or subheading (6) without dots.
FDA_IMPORT = "https://www.fda.gov/industry/import-program-food-and-drug-administration-fda"
RULES = [
    (("02", "03", "04", "07", "08", "09", "10", "11", "12", "13", "15", "16", "17", "18", "19", "20", "21", "22", "23"),
     "FDA (food)",
     "Food and animal feed are regulated by the Food and Drug Administration. FDA must receive prior notice before the shipment arrives, and the foreign facility that makes, processes or packs the food must be registered with FDA.",
     "https://www.fda.gov/food/food-imports-exports/importing-food-products-united-states"),
    (("0201", "0202", "0203", "0204", "0205", "0206", "0207", "0208", "0209", "0210", "1601", "1602"),
     "USDA FSIS",
     "Meat and poultry products must come from a country and establishment that the USDA Food Safety and Inspection Service has found eligible, travel with a foreign inspection certificate, and are reinspected at an FSIS import establishment.",
     "https://www.fsis.usda.gov/inspection/import-export/import-guidance"),
    (("01", "06", "07", "08", "1209"),
     "USDA APHIS",
     "Live animals, live plants, seeds for planting and fresh fruit and vegetables may need an import permit from USDA’s Animal and Plant Health Inspection Service and a veterinary or phytosanitary certificate from the exporting country. Many are inspected on arrival.",
     "https://www.aphis.usda.gov/"),
    (("44", "9401", "9403"),
     "USDA APHIS (Lacey Act)",
     "Wood and many products made from plants, including wooden furniture, may need a Lacey Act plant and plant product declaration naming the genus, species and country of harvest of the wood.",
     "https://www.aphis.usda.gov/plant-imports/lacey-act"),
    (("0106", "43", "9601"),
     "U.S. Fish and Wildlife Service",
     "Wildlife and products made from wildlife, such as furskins, shell and ivory, must usually be declared to the Fish and Wildlife Service and may need a CITES permit. Commercial importers may need an FWS import/export license.",
     "https://www.fws.gov/program/office-of-law-enforcement"),
    (("03", "1604", "1605"),
     "NOAA Fisheries",
     "Some fish and seafood species are covered by NOAA Fisheries’ Seafood Import Monitoring Program, which requires harvest and landing data at entry and an International Fisheries Trade Permit for the importer.",
     "https://www.fisheries.noaa.gov/international/seafood-import-monitoring-program"),
    (("2203", "2204", "2205", "2206", "2207", "2208"),
     "TTB (alcohol)",
     "Importers of wine, beer and spirits need a federal basic permit from the Alcohol and Tobacco Tax and Trade Bureau, and labels need a certificate of label approval (COLA). Alcohol is also food, so FDA prior notice applies.",
     "https://www.ttb.gov/import-export/itd/importing-bottled-alcohol-beverages-into-the-united-states"),
    (("2401", "2402", "2403", "2404"),
     "FDA (tobacco) and TTB",
     "Tobacco and nicotine products are regulated by FDA’s Center for Tobacco Products, and many need FDA marketing authorization. Importers of tobacco products also need a permit from TTB.",
     "https://www.fda.gov/tobacco-products/products-guidance-regulations/importing-and-exporting"),
    (("30",),
     "FDA (drugs)",
     "Drugs must be made in an FDA-registered establishment, listed with FDA, and approved or otherwise legally marketed in the United States before they can be imported for sale.",
     FDA_IMPORT),
    (("3303", "3304", "3305", "3306", "3307", "3401"),
     "FDA (cosmetics)",
     "Cosmetics are regulated by FDA. Facilities that make or process cosmetics for the U.S. market must be registered and products listed with FDA, and products must meet U.S. labeling and ingredient rules. Some soaps are regulated by CPSC instead.",
     "https://www.fda.gov/industry/regulated-products/cosmetics-overview"),
    (("9018", "9019", "9020", "9021", "9022"),
     "FDA (medical devices)",
     "Medical devices need FDA establishment registration and device listing, and many need FDA clearance or approval before they can be imported.",
     FDA_IMPORT),
    (("851650", "8528", "901320"),
     "FDA (radiation-emitting products)",
     "Electronic products that emit radiation, such as microwave ovens, televisions and monitors, and lasers, must meet FDA performance standards. The filer declares how the product complies.",
     "https://www.fda.gov/radiation-emitting-products"),
    (("3808",),
     "EPA (pesticides)",
     "Pesticides and pesticide devices need an EPA Notice of Arrival before the shipment arrives, and pesticides must be registered with EPA.",
     "https://www.epa.gov/compliance/importing-and-exporting-pesticides-and-devices"),
    (("28", "29", "38"),
     "EPA (TSCA chemicals)",
     "Chemical substances, alone or in mixtures, must comply with the Toxic Substances Control Act. The importer certifies at entry that the chemical complies with TSCA or is not subject to it.",
     "https://www.epa.gov/tsca-import-export-requirements"),
    (("8407", "8408", "8701", "8702", "8703", "8704", "8711"),
     "EPA (engines and vehicles)",
     "Vehicles and engines must be covered by an EPA certificate of conformity for emissions. Imports that do not conform are declared to EPA and allowed only under specific exemptions.",
     "https://www.epa.gov/importing-vehicles-and-engines"),
    (("8702", "8703", "8704", "8711", "4011"),
     "NHTSA",
     "Motor vehicles and motor vehicle equipment, including tires, must meet Federal Motor Vehicle Safety Standards. Vehicles are declared to the National Highway Traffic Safety Administration on form HS-7.",
     "https://www.nhtsa.gov/importing-vehicle"),
    (("93",),
     "ATF",
     "Firearms, ammunition and other defense articles on the U.S. Munitions Import List need an import permit from the Bureau of Alcohol, Tobacco, Firearms and Explosives unless an exemption applies.",
     "https://www.atf.gov/firearms/import-firearms-ammunition-and-implements-war"),
]

CPSC_TEXT = {
    "CP2": "CPSC certificate data is required",
    "CP1": "CPSC certificate data may be needed",
}


def dotted(p):
    return p if len(p) <= 4 else f"{p[:4]}.{p[4:6]}" + (f".{p[6:8]}" if len(p) > 6 else "") + (f".{p[8:]}" if len(p) > 8 else "")


def load(data_dir):
    p = Path(data_dir) / "pga" / "cpsc.json"
    return json.loads(p.read_text()) if p.exists() else None


def rules_for(code):
    """Rules matching a heading (4 digits) or longer code. Returns (rule, narrower_prefix_or_None)."""
    out = []
    for r in RULES:
        hit = None
        for p in r[0]:
            if code.startswith(p):
                hit = (r, None)
                break
            if p.startswith(code) and hit is None:
                hit = (r, p)
        if hit:
            out.append(hit)
    return out


def human(d):
    import datetime as dt
    return dt.date.fromisoformat(d).strftime("%B %-d, %Y") if d else ""


def section(heading, cpsc):
    """HTML block for an HTS heading page, or '' when nothing applies."""
    rs = rules_for(heading)
    flags = {k: v for k, v in (cpsc or {}).get("codes", {}).items() if k.startswith(heading)}
    if not rs and not flags:
        return ""
    items = "".join(
        f'<li><b>{e(r[1])}</b>{f" (subheading {dotted(p)})" if p else ""}: {e(r[2])} <a href="{r[3]}" rel="noopener">Agency guidance</a></li>' for r, p in rs)
    tbl = ""
    if flags:
        trs = "".join(f'<tr><td class="c">{dotted(k)}</td><td>{e(v[0])}</td><td>{e(CPSC_TEXT[v[0]])}</td><td>{e(v[1])}</td></tr>' for k, v in flags.items())
        tbl = (f'<h3>CPSC eFiling flags in this heading</h3><p>The Consumer Product Safety Commission flags these tariff lines for its electronic certificate of compliance '
               f'(list dated {human(cpsc["list_date"])}). CP2 means certificate data is required; CP1 means it may be needed, depending on the product.</p>'
               f'<div class="tablewrap"><table class="hts"><thead><tr><th>Code</th><th>Flag</th><th>Meaning</th><th>CPSC category</th></tr></thead><tbody>{trs}</tbody></table></div>')
    return (f'<section style="padding-top:0"><div class="wrap"><h2>Other agencies: documents and permits</h2>'
            f'<p>Besides paying duty, goods in heading {heading} may need to meet the rules of other U.S. agencies before CBP releases them.</p>'
            f'{f"<ul>{items}</ul>" if items else ""}{tbl}'
            f'<p class="note">This is a starting point, not a complete list: whether a rule applies depends on the exact product and its intended use. '
            f'<a href="{URL}">Check another code</a> or ask a licensed customs broker.</p></div></section>')


def build(pages, page, intro, data_dir):
    cpsc = load(data_dir)
    codes = (cpsc or {}).get("codes", {})
    rules_js = json.dumps([[list(r[0]), r[1], r[2], r[3]] for r in RULES], separators=(",", ":"))
    crumbs = [("/", "LoadAndDuty"), (URL, "Import requirements")]
    body = intro("Import requirements by HTS code",
                 "Enter an HTS code to see which other U.S. agencies, such as FDA, USDA, EPA or CPSC, may require documents, permits or data before your goods are released.", crumbs)
    src = (f'CPSC flags from the <a href="{cpsc["source"]}" rel="noopener">CPSC eFiling HTS list</a> dated {human(cpsc["list_date"])}, checked weekly. ' if cpsc else "")
    body += f"""<section><div class="wrap"><form class="panel" id="pg" role="search"><h2>Check an HTS code</h2>
<div class="row lkrow"><label class="f">HTS code (4 to 10 digits)<input name="q" inputmode="numeric" autocomplete="off" placeholder="e.g. 9503.00 or 2204.21.5060"></label><button class="btn" type="submit">Check</button></div></form>
<div id="pgo" aria-live="polite" style="margin-top:16px"></div>
<p class="note">Don’t know the code? <a href="/hts-code-lookup/">Find it with the HTS code lookup</a>.</p></div></section>
<section style="padding-top:0"><div class="wrap prose">
<h2>How other agencies get involved at the border</h2>
<p>CBP collects duty, but dozens of other federal agencies, called partner government agencies (PGAs), set rules for what may enter the United States. When an entry is filed, the HTS code on each line can carry a <b>PGA flag</b> that tells the filer an agency requires data for that product, or may require it. The filer then sends the agency’s data with the entry, or a disclaimer stating the product is not regulated by that agency.</p>
<p>The flags are a guide, not the full rule. A product can be regulated even when its code has no flag, and a flagged code can cover products the agency does not regulate. Whether a rule applies depends on what the product is and how it will be used.</p>
<h2>What this tool shows</h2>
<ul><li><b>CPSC flags for exact codes.</b> The Consumer Product Safety Commission publishes the HTS codes it flags for its electronic certificate of compliance: <b>CP2</b> (certificate data required) and <b>CP1</b> (may be needed). {len(codes):,} codes are on the current list.</li>
<li><b>Agency rules by product group.</b> Most agencies, including FDA, USDA, EPA and NHTSA, do not publish a public code-by-code list. For them the tool shows which agency usually regulates goods in that chapter or heading, with a link to the agency’s own import guidance.</li></ul>
<h2>Common documents and approvals</h2>
<ul><li><b>FDA prior notice</b> for food and feed, sent before arrival.</li>
<li><b>Permits and certificates</b> from USDA APHIS for live animals, plants, seeds and fresh produce.</li>
<li><b>Certificate of compliance</b> for consumer products covered by CPSC safety rules, and children’s product certificates for children’s products.</li>
<li><b>EPA and DOT declarations</b> for vehicles, engines and motor vehicle equipment.</li>
<li><b>Permits</b> from TTB for alcohol and tobacco importers, and from ATF for firearms and ammunition.</li></ul>
<p class="note">{src}Agency rules reviewed {human(REVIEWED)}. This is general information, not legal advice; a licensed customs broker can confirm what your product needs.</p>
</div></section>
<script>(function(){{var R={rules_js},C={json.dumps(codes, separators=(",", ":"))},T={json.dumps(CPSC_TEXT)},f=document.getElementById('pg'),o=document.getElementById('pgo');
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c];}});}}
function dot(p){{return p.length<=4?p:p.slice(0,4)+'.'+p.slice(4,6)+(p.length>6?'.'+p.slice(6,8):'')+(p.length>8?'.'+p.slice(8):'');}}
function run(){{var q=f.q.value.replace(/\\D/g,'');if(q.length<4){{o.innerHTML=f.q.value.trim()?'<p class="note">Enter at least the first 4 digits of the HTS code.</p>':'';return;}}
var h='',n=0;R.forEach(function(r){{var hit=null;r[0].forEach(function(p){{if(q.indexOf(p)===0)hit='';else if(hit===null&&p.indexOf(q)===0)hit=p;}});
if(hit!==null){{n++;h+='<li><b>'+esc(r[1])+'</b>'+(hit?' (subheading '+dot(hit)+')':'')+': '+esc(r[2])+' <a href="'+r[3]+'" rel="noopener">Agency guidance</a></li>';}}}});
var fl=Object.keys(C).filter(function(k){{return k.indexOf(q)===0||q.indexOf(k)===0;}}).slice(0,60),t='';
if(fl.length)t='<h3>CPSC eFiling flags</h3><div class="tablewrap"><table class="hts"><thead><tr><th>Code</th><th>Flag</th><th>Meaning</th><th>CPSC category</th></tr></thead><tbody>'+fl.map(function(k){{return '<tr><td class="c">'+dot(k)+'</td><td>'+C[k][0]+'</td><td>'+T[C[k][0]]+'</td><td>'+esc(C[k][1])+'</td></tr>';}}).join('')+'</tbody></table></div>';
var link='<p><a href="/hts/'+q.slice(0,4)+'/">Duty rates for heading '+q.slice(0,4)+'</a></p>';
o.innerHTML=(n||fl.length)?(n?'<h3>Agencies that may be involved</h3><ul>'+h+'</ul>':'')+t+link:'<p><b>No agency rule or CPSC flag on our list matches '+dot(q)+'.</b> That does not mean none applies: check what the product is and how it will be used, or ask a customs broker.</p>'+link;}}
f.addEventListener('submit',function(ev){{ev.preventDefault();run();}});f.q.addEventListener('input',run);}})();</script>"""
    pages[URL] = page(URL, "Import Requirements by HTS Code: FDA, USDA, EPA and CPSC rules | LoadAndDuty",
                      "Enter an HTS code to see which U.S. agencies, such as FDA, USDA, EPA or CPSC, may require documents, permits or data at import, with CPSC eFiling flags for exact codes.", body, URL)
    return cpsc

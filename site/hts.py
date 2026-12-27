"""HTS code lookup, heading pages and import duty calculator, from hts/ (built by pipelines/usitc_hts.py)."""
import json
import tool_notes
import page_notes
import re
import uk_compare
import world_compare
import pga, shutil
from html import escape as e
from pathlib import Path

MPF = {"rate": 0.3464, "min": 34.58, "max": 670.86, "fy": "fiscal year 2027 (from October 1, 2026)"}
HMF = 0.125

CSS = """<style>.hts{width:100%;border-collapse:collapse;font-size:15px}.hts th,.hts td{text-align:left;padding:8px 10px;border-bottom:1px solid #E3E5EA;vertical-align:top}
.hts th{background:#F2F3F5;font-size:13px}.hts td.c{white-space:nowrap;font-variant-numeric:tabular-nums}.hts tr.h td{font-weight:700;background:#FAFAFB}
.hts tr:target td{background:#FFF4E5}.hts.uk tr.g td{border-top:2px solid #D5D8DE}.hts .n{display:block;font-size:13px;color:#5B5F6B;margin-top:4px}.hts .r{white-space:nowrap}
.hl{list-style:none;padding:0;margin:0}.hl li{padding:10px 0;border-bottom:1px solid #E3E5EA}.hl b{display:inline-block;min-width:76px;font-variant-numeric:tabular-nums}
.chg{display:grid;grid-template-columns:repeat(auto-fill,minmax(82px,1fr));gap:8px}.chg a{display:block;text-align:center;padding:10px 0;background:#fff;border:1px solid #DFE1E6;border-radius:10px;text-decoration:none;font-weight:700;color:#18171C}
.sres{list-style:none;padding:0;margin:12px 0 0}.sres li{padding:10px 0;border-bottom:1px solid #E3E5EA}.sres a{font-weight:700}
#dc .row{display:grid;grid-template-columns:1fr 1fr;gap:10px}#dc .lkrow{grid-template-columns:1fr}@media(min-width:600px){#dc .lkrow{grid-template-columns:1fr auto}}#dc input,#dc select{width:100%;min-width:0;box-sizing:border-box}
.warn{background:#FFF4E5;border-left:4px solid #FFA514;padding:10px 14px;border-radius:8px}</style>"""

CALC_JS = r"""<script>(function(){
window.LAD=window.LAD||{};
function parse(t){t=String(t||'').trim();if(!t)return null;if(/^free$/i.test(t))return {ad:0,sp:[],ok:true};
var parts=t.split('+'),ad=0,sp=[],ok=true;parts.forEach(function(p){p=p.trim();var m;
if((m=p.match(/^([\d.]+)%$/)))ad+=parseFloat(m[1]);
else if((m=p.match(/^([\d.]+)¢\/([^\s(]+)/)))sp.push({a:parseFloat(m[1])/100,u:m[2]});
else if((m=p.match(/^\$([\d.]+)\/([^\s(]+)/)))sp.push({a:parseFloat(m[1]),u:m[2]});
else ok=false;});return {ad:ad,sp:sp,ok:ok};}
function usd(x){return '$'+x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});}
LAD.duty=function(F,rate,out){var v=parseFloat(String(F.v.value).replace(/[$,]/g,'')),q=parseFloat(String(F.qty.value).replace(/,/g,'')),mode=F.mode.value,p=parse(rate),$=function(i){return out.querySelector('[data-o='+i+']');};
var qlab=F.querySelector('[data-qlab]');if(p&&p.sp.length){qlab.parentNode.style.display='';qlab.textContent='Quantity ('+p.sp[0].u+')';}else{qlab.parentNode.style.display='none';}
$('rate').textContent=rate||'–';
if(!(v>=0)||!p){['duty','mpf','hmf','tot'].forEach(function(i){$(i).textContent='–';});$('msg').textContent=p?'Enter the customs value.':'No rate on this line; choose an 8- or 10-digit line.';return;}
if(!p.ok){$('duty').textContent='See rate';$('msg').textContent='This rate cannot be worked out automatically: '+rate;}
var d=v*p.ad/100,need=false;p.sp.forEach(function(s){if(q>=0)d+=s.a*q;else need=true;});
var mpf=v>2500?Math.min(Math.max(v*__MPF__/100,__MIN__),__MAX__):0,hmf=mode==='ocean'?v*__HMF__/100:0;
if(p.ok){$('duty').textContent=need?'Enter quantity':usd(d);$('msg').textContent=v>2500?'Formal entry: MPF '+__MPF__+'% (min $__MIN__, max $__MAX__).':'Under $2,500 this is usually an informal entry with a flat processing fee instead of the MPF shown here.';}
$('mpf').textContent=v>2500?usd(mpf):'–';$('hmf').textContent=mode==='ocean'?usd(hmf):'–';$('tot').textContent=(p.ok&&!need)?usd(d+mpf+hmf):'–';};
})();</script>""".replace("__MPF__", str(MPF["rate"])).replace("__MIN__", f'{MPF["min"]:.2f}').replace("__MAX__", f'{MPF["max"]:.2f}').replace("__HMF__", str(HMF))


def calc_form(select_html, extra=""):
    f = lambda n, l, s="": f'<label class="f"{s}>{l}<input name="{n}" inputmode="decimal" autocomplete="off"></label>'
    return f"""<div class="calc"><form class="panel" id="dc" novalidate><h2>Import duty estimate</h2>{select_html}
<div class="row" style="margin-top:10px">{f("v", "Customs value (US$)")}<label class="f" style="display:none"><span data-qlab>Quantity</span><input name="qty" inputmode="decimal" autocomplete="off"></label></div>
<label class="f" style="margin-top:10px">Arrives by<select name="mode"><option value="ocean">Ocean (harbor maintenance fee applies)</option><option value="air">Air, truck or rail</option></select></label>{extra}</form>
<aside class="result" id="dco" aria-live="polite"><div class="k">Estimated duty and fees</div><div class="v" data-o="tot">–</div><div class="bar"></div>
<dl><dt>General duty rate</dt><dd data-o="rate">–</dd><dt>Duty</dt><dd data-o="duty">–</dd><dt>Merchandise processing fee</dt><dd data-o="mpf">–</dd><dt>Harbor maintenance fee</dt><dd data-o="hmf">–</dd></dl>
<p class="msg" data-o="msg"></p></aside></div>"""


WARN = """<p class="warn">The general (normal trade relations) rate is only the starting point. Additional duties in Chapter 99 of the HTS, such as Section 232 or Section 301 tariffs and other trade actions, can apply on top depending on the product and country of origin, and free trade agreements can lower the rate. Lines marked with a “See 9903…” note have such additional duties. Check with a licensed customs broker before you price a shipment.</p>"""


def load(src):
    src = Path(src)
    if not (src / "meta.json").exists():
        return None, {}
    meta = json.loads((src / "meta.json").read_text())
    chapters = {f.stem: json.loads(f.read_text()) for f in sorted((src / "ch").glob("*.json"))}
    return meta, chapters


def headings(rows):
    """Group lines by their 4-digit heading. Some headings appear only as an indent-0 line such as 8712.00."""
    out, cur = [], None
    for r in rows:
        h = r[0][:4]
        if cur is None or cur[0][0] != h:
            if len(r[0]) == 4:
                cur = [r, []]
            else:
                cur = [[h, 0, r[2], "", "", "", "", [], 0], [r]]
            out.append(cur)
        else:
            cur[1].append(r)
    return out


SECTIONS = [(1, 5, "I", "live animals and animal products"), (6, 14, "II", "vegetable products"), (15, 15, "III", "animal, vegetable or microbial fats and oils"),
            (16, 24, "IV", "prepared foodstuffs, beverages and tobacco"), (25, 27, "V", "mineral products"), (28, 38, "VI", "products of the chemical or allied industries"),
            (39, 40, "VII", "plastics and rubber"), (41, 43, "VIII", "hides, skins, leather and furskins"), (44, 46, "IX", "wood, cork and plaiting materials"),
            (47, 49, "X", "pulp, paper and printed matter"), (50, 63, "XI", "textiles and textile articles"), (64, 67, "XII", "footwear, headgear, umbrellas and similar articles"),
            (68, 70, "XIII", "articles of stone, ceramic and glass"), (71, 71, "XIV", "pearls, precious stones and precious metals"), (72, 83, "XV", "base metals and articles of base metal"),
            (84, 85, "XVI", "machinery and electrical equipment"), (86, 89, "XVII", "vehicles, aircraft and vessels"), (90, 92, "XVIII", "optical, measuring and medical instruments, clocks and musical instruments"),
            (93, 93, "XIX", "arms and ammunition"), (94, 96, "XX", "miscellaneous manufactured articles"), (97, 97, "XXI", "works of art and antiques"),
            (98, 99, "XXII", "special classification provisions and temporary modifications, which are specific to the United States")]


def _adval(x):
    """A plain percentage rate as a number, 0 for Free, None for specific or compound rates."""
    if x == "Free":
        return 0.0
    try:
        return float(x.rstrip("%")) if x.endswith("%") else None
    except ValueError:
        return None


PROGRAMS = {"AU": "Australia", "BH": "Bahrain", "CL": "Chile", "CO": "Colombia", "IL": "Israel", "JO": "Jordan", "JP": "Japan", "KR": "South Korea", "MA": "Morocco", "OM": "Oman",
            "P": "the Dominican Republic and Central America (CAFTA-DR)", "PA": "Panama", "PE": "Peru", "S": "Canada and Mexico (USMCA)", "SG": "Singapore"}


def rate_lines(rows):
    """One row per 8-digit line of a heading, wherever its rate is printed, with the code cut to 8 digits."""
    by8 = {}
    for r in rows:
        if r[3] and len(r[0]) >= 10:
            by8.setdefault(r[0][:10], r)
    return [[k] + list(r[1:]) for k, r in by8.items()]


def _pct(v):
    return "Free" if v == 0 else f"{v:g}%"


def rate_range(rated):
    """(lowest, highest, number of non-percentage rates) of the general column; None where there is no percentage rate."""
    vals = [_adval(r[3]) for r in rated]
    simple = [v for v in vals if v is not None]
    return (min(simple), max(simple), len(vals) - len(simple)) if simple else (None, None, len(vals))


# heading: everyday Chinese and Spanish names; the official wording is on each heading page
POPULAR_LOCAL = {
    "8471": ("计算机及其部件", "Computadoras y sus unidades"),
    "8517": ("手机与网络通信设备", "Teléfonos y equipos de red"),
    "8528": ("显示器、投影机与电视机", "Monitores, proyectores y televisores"),
    "8518": ("麦克风、扬声器与耳机", "Micrófonos, altavoces y audífonos"),
    "8504": ("变压器、电源适配器与充电器", "Transformadores y fuentes de poder"),
    "8507": ("蓄电池（含锂电池）", "Acumuladores y baterías recargables"),
    "9403": ("家具（坐具除外）", "Muebles, excepto asientos"),
    "9401": ("坐具：椅子与沙发", "Asientos, sillas y sofás"),
    "9405": ("灯具与照明装置", "Lámparas y aparatos de alumbrado"),
    "6109": ("针织T恤衫与背心", "Camisetas de punto"),
    "6110": ("针织毛衣与套头衫", "Suéteres y pulóveres de punto"),
    "6203": ("男式西服、外套与长裤", "Trajes, chaquetas y pantalones para hombre"),
    "6204": ("女式套装、连衣裙与裤子", "Trajes, vestidos y pantalones para mujer"),
    "6403": ("皮革制鞋面的鞋靴", "Calzado con parte superior de cuero"),
    "4202": ("箱包与手提袋", "Maletas, bolsas y estuches"),
    "8708": ("汽车零件与附件", "Partes y accesorios para automóviles"),
    "8712": ("自行车", "Bicicletas"),
    "4011": ("新的橡胶充气轮胎", "Neumáticos nuevos"),
    "9503": ("玩具", "Juguetes"),
    "9506": ("体育与健身用品", "Artículos deportivos y de gimnasio"),
    "8481": ("阀门与水龙头", "Válvulas y grifos"),
    "8414": ("泵、压缩机与风扇", "Bombas, compresores y ventiladores"),
    "3926": ("其他塑料制品", "Las demás manufacturas de plástico"),
    "7326": ("其他钢铁制品", "Las demás manufacturas de hierro o acero"),
}


def popular(chapters):
    """[(heading, general-rate range)] for commonly imported products, in the order of POPULAR_LOCAL (used by the Chinese and Spanish home pages)."""
    out = {}
    for rows in chapters.values():
        for h, lines in headings(rows):
            if h[0] in POPULAR_LOCAL:
                out[h[0]] = rate_range(rate_lines(lines))
    return [(h, out[h]) for h in POPULAR_LOCAL if h in out]


def programs(rated):
    """Trade agreement partners whose goods enter free on every dutiable line of the heading, and on some of them."""
    dutiable = [r for r in rated if r[3] != "Free"]
    if not dutiable:
        return [], []
    sets = []
    for r in dutiable:
        m = re.match(r"Free \(([^)]*)\)", r[4])
        sets.append({x.strip().rstrip("+*") for x in m.group(1).split(",")} if m else set())
    every, some = set.intersection(*sets), set.union(*sets)
    names = lambda codes: [n for c, n in PROGRAMS.items() if c in codes]
    return names(every), names(some - every)


def _join(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def heading_summary(h, rows, ch, chapter_rates):
    """What the tariff lines of one heading say, computed from the lines themselves."""
    n = int(ch)
    rated = rate_lines(rows)
    if not rated or n >= 98:
        return ""
    lo, hi, other = rate_range(rated)
    free = sum(r[3] == "Free" for r in rated)
    stat = sum(len(r[0]) == 13 for r in rows)
    k = len(rated)
    out = [f"Heading {h} has {k} tariff line{'s' if k != 1 else ''} with a duty rate" + (f" and {stat} ten-digit code{'s' if stat != 1 else ''} to choose from on an entry" if stat else "") + "."]
    if free == k:
        out.append("The line is free of duty at the general rate, whatever country with normal trade relations the goods come from." if k == 1 else
                   "All of them are free of duty at the general rate, whatever country with normal trade relations the goods come from.")
    else:
        if free:
            out.append(f"{free} of the {k} {'is' if free == 1 else 'are'} free of duty at the general rate.")
        elif k > 1:
            out.append("None of them is free of duty at the general rate.")
        if hi:
            tops = [r for r in rated if _adval(r[3]) == hi]
            low = min((v for v in (_adval(r[3]) for r in rated) if v), default=None)
            if k == 1:
                out.append(f"Its general rate is {hi:g}%.")
            elif low == hi:
                out.append(f"The {'only percentage rate' if other else 'only rate above zero'} is {hi:g}%.")
            else:
                out.append(f"Percentage rates above zero run from {low:g}% to {hi:g}%; the highest applies to {tops[0][0]}" + (f" and {len(tops) - 1} more line{'s' if len(tops) > 2 else ''}" if len(tops) > 1 else "") + ".")
        if other:
            out.append(("The rate" if k == 1 else "The rate on all of them" if other == k else f"The rate on {other} line{'s' if other != 1 else ''}") + " is not a plain percentage: it depends on weight, count or other measures, so two shipments of the same value can owe different duty.")
    cmp_ = ""
    if hi is not None and not other and len(chapter_rates) > 5:
        dut = sum(v > hi for v in chapter_rates)
        if hi > 0:
            cmp_ = (f"Across chapter {n}, {dut * 100 // len(chapter_rates)}% of lines with a percentage rate are taxed at more than {hi:g}%." if dut else
                    f"No line in chapter {n} has a percentage rate above {hi:g}%, so this heading sits at the top of its chapter.")
    para2 = ""
    if free < k:
        every, some = programs(rated)
        if every:
            para2 = f"Goods that qualify as originating in {_join(every)} enter free on every dutiable line here."
        if some:
            para2 += (" " if para2 else "") + f"For {_join(some)}, only some of the lines are free."
        if not every and not some:
            para2 = "No free trade agreement partner is listed as free on these lines, so check the Special column for reduced rates."
        para2 += " Origin has to be proved under the rules of each agreement; shipping from a partner country is not enough."
    c2 = [_adval(r[5]) for r in rated if _adval(r[5]) is not None]
    para3 = (f"Column 2, for the few countries without normal trade relations, goes up to {max(c2):g}% in this heading. " if c2 and max(c2) > 0 else "") + \
        "Additional duties under Chapter 99, such as Section 232 and Section 301, come on top of these rates and are not included."
    paras = "".join(f"<p>{p.strip()}</p>" for p in (" ".join(out) + (" " + cmp_ if cmp_ else ""), para2, para3) if p.strip())
    return f'<div class="prose" style="margin-bottom:20px"><h2>Duty on heading {h} in brief</h2>{paras}</div>'


def chapter_summary(ch, hs, e=lambda x: x):
    """Summary paragraph and per-heading table for a chapter page, computed from the tariff lines themselves."""
    n = int(ch)
    sec = next((x for x in SECTIONS if x[0] <= n <= x[1]), None)
    trs, tot, free, top = "", 0, 0, (None, None)
    for h, rows in hs:
        rated = rate_lines(rows)
        vals = [(_adval(r[3]), r) for r in rated]
        tot += len(rated)
        free += sum(1 for v, _ in vals if v == 0)
        for v, r in vals:
            if v is not None and (top[0] is None or v > top[0]):
                top = (v, r)
        simple = sorted({v for v, _ in vals if v is not None})
        other = sum(1 for v, _ in vals if v is None)
        if not rated:
            rng = "see heading"
        elif simple and not other:
            f = lambda v: "Free" if v == 0 else f"{v:g}%"
            rng = f(simple[0]) if len(simple) == 1 else f"{f(simple[0])} to {f(simple[-1])}"
        elif simple:
            f = lambda v: "Free" if v == 0 else f"{v:g}%"
            rng = (f(simple[0]) if len(simple) == 1 else f"{f(simple[0])} to {f(simple[-1])}") + ", plus specific rates"
        else:
            rng = "specific rates"
        trs += f'<tr><td class="c"><a href="/hts/{h[0]}/"><b>{h[0]}</b></a></td><td>{e(short(h[2], 160))}</td><td class="r">{len(rated) or ""}</td><td class="r">{rng}</td></tr>'
    parts = [f"Chapter {n} of the Harmonized Tariff Schedule has {len(hs)} heading{'s' if len(hs) != 1 else ''} and {tot} rated tariff lines at the 8-digit level."] if tot else []
    if sec:
        parts.insert(0, f"Chapter {n} belongs to Section {sec[2]} of the tariff, {sec[3]}.")
    if n >= 98:
        parts = parts[:1] + [f"It has {len(hs)} headings. Its provisions work differently from the rest of the tariff: they set special treatment, temporary reductions and additional duties that apply on top of the rate in chapters 1 to 97, so the rates below are not ordinary import duties."]
    elif tot:
        if free == tot:
            parts.append("Every one of them is free of duty at the general (most-favored-nation) rate.")
        elif free:
            parts.append(f"{free} of them ({free * 100 // tot}%) are free of duty at the general (most-favored-nation) rate.")
        else:
            parts.append("None of them is free of duty at the general (most-favored-nation) rate.")
        if top[0]:
            parts.append(f'The highest percentage rate in the chapter is {top[0]:g}%, on <a href="/hts/{top[1][0][:4]}/">{top[1][0]}</a>.')
    note = ("The general rate is only the starting point: additional duties under Section 232, Section 301 and other measures, and lower rates under trade agreements, "
            "are applied on top of or instead of it. Open a heading for its special and Column 2 rates and a duty calculator.")
    return (f'<div class="prose"><p>{" ".join(parts)}</p><p>{note}</p></div>'
            f'<div class="tablewrap"><table class="hts"><thead><tr><th>Heading</th><th>Description</th><th>Rated lines</th><th>General duty</th></tr></thead><tbody>{trs}</tbody></table></div>')


def short(t, n=70):
    t = t.rstrip(":;,. ")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def build(pages, page, intro, others, src, dist, cpsc=None, uk=None, world=None):
    meta, chapters = load(src)
    tool = "/hts-code-lookup/"
    crumbs = [("/", "LoadAndDuty"), (tool, "HTS code lookup")]
    if not meta:
        body = intro("HTS code lookup", "The U.S. tariff schedule is being collected from the USITC; the lookup will be ready after the next update.", crumbs)
        pages[tool] = page(tool, "HTS Code Lookup and U.S. Import Duty Rates | LoadAndDuty", "Search the U.S. Harmonized Tariff Schedule by keyword or code.", body, tool)
        return None
    shutil.copytree(Path(src) / "ch", dist / "data" / "hts" / "ch", dirs_exist_ok=True)
    shutil.copy(Path(src) / "search.json", dist / "data" / "hts" / "search.json")
    rel = e(meta["release"])
    hall = {ch: headings(rows) for ch, rows in chapters.items()}

    # ---- tool page
    grid = '<div class="chg">' + "".join(f'<a href="/hts/chapter-{ch}/">{int(ch)}</a>' for ch in chapters) + "</div>"
    body = intro("HTS code lookup", f"Search the U.S. Harmonized Tariff Schedule by product or code and see the duty rate. {meta['lines']:,} tariff lines from the {rel}.", crumbs)
    body += f"""{CSS}<section><div class="wrap"><form class="panel" id="hs" role="search"><h2>Find an HTS code</h2>
<div class="row lkrow"><label class="f">Product or code<input name="q" autocomplete="off" placeholder="e.g. bicycle tires or 8471.30"></label><button class="btn" type="submit">Search</button></div></form>
<p class="note" id="hsn" aria-live="polite" style="margin-top:10px"></p><ul class="sres" id="hsr"></ul>
<p style="margin-top:20px"><a href="/hts/popular-imports/">HTS codes for common imports: furniture, electronics, clothing, car parts and more</a></p>
<h2 style="margin-top:32px">Browse by chapter</h2>{grid}
<div class="prose" style="margin-top:28px"><h2>How HTS codes work</h2>
<p>The first six digits are the international Harmonized System code, shared by more than 200 countries. The United States adds two digits for the duty rate (the 8-digit subheading) and two more for statistics (the 10-digit line you declare on the entry).</p>
<p>Each line has three rate columns. <b>General</b> is the normal rate for most countries. <b>Special</b> lists lower rates under free trade agreements and preference programs, by program code. <b>Column 2</b> applies to the few countries without normal trade relations with the United States.</p>
{WARN}
{tool_notes.HTS}{tool_notes.HTS_SRC}
<p class="note">Source: U.S. International Trade Commission, Harmonized Tariff Schedule ({rel}), public domain. Classification is the importer’s responsibility; CBP rulings (CROSS) and a licensed customs broker can confirm it.</p>
<p><a href="/import-duty-calculator/">Open the import duty calculator</a></p></div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(tool)}</div></section>
<script>(function(){{var F=document.getElementById('hs'),N=document.getElementById('hsn'),R=document.getElementById('hsr'),D=null;
function esc(s){{return String(s).replace(/[&<>"]/g,function(m){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[m];}});}}
function go(ev){{if(ev)ev.preventDefault();var q=F.q.value.trim();if(!q)return;var c=q.replace(/[^0-9]/g,'');
if(/^[\\d.\\s]+$/.test(q)&&c.length>=4){{location.href='/hts/'+c.slice(0,4)+'/'+(c.length>4?'#h'+c:'');return;}}
if(!D){{N.textContent='Loading the tariff schedule…';fetch('/data/hts/search.json').then(function(r){{return r.json();}}).then(function(d){{D=d;go();}}).catch(function(){{N.textContent='The search could not load. Please try again.';}});return;}}
var w=q.toLowerCase().split(/\\s+/).filter(function(x){{return x.length>1;}}),hit=[];
for(var i=0;i<D.length&&hit.length<60;i++){{var t=D[i][1].toLowerCase();if(w.every(function(x){{return t.indexOf(x)>=0;}}))hit.push(D[i]);}}
N.textContent=hit.length?(hit.length>=60?'First 60 matches. Add a word to narrow it down.':hit.length+' matches.'):'No match. Try a more general word, or browse by chapter.';
R.innerHTML=hit.map(function(h){{var c=h[0].replace(/\\./g,'');return '<li><a href="/hts/'+c.slice(0,4)+'/#h'+c+'">'+h[0]+'</a><br>'+esc(h[1])+'</li>';}}).join('');
history.replaceState(null,'','?q='+encodeURIComponent(q));}}
F.addEventListener('submit',go);var p=new URLSearchParams(location.search).get('q');if(p){{F.q.value=p;go();}}}})();</script>"""
    pages[tool] = page(tool, "HTS Code Lookup: search U.S. tariff codes and duty rates | LoadAndDuty",
                       f"Free HTS code lookup: search the U.S. Harmonized Tariff Schedule ({meta['release']}) by product or code and see general, special and Column 2 duty rates.", body, tool)

    # ---- duty calculator page
    url = "/import-duty-calculator/"
    sel = '<div class="row lkrow"><label class="f">HTS code<input name="code" inputmode="decimal" autocomplete="off" placeholder="e.g. 8712.00.15"></label><button class="btn" type="button" id="dcl">Find</button></div><p class="note" id="dcd" style="margin:8px 0 0"></p>'
    body = intro("U.S. import duty calculator", f"Estimate duty, merchandise processing fee and harbor maintenance fee for any HTS code, with rates from the {rel}.",
                 [("/", "LoadAndDuty"), (url, "Import duty calculator")])
    body += f"""{CSS}<section><div class="wrap">{calc_form(sel)}<div style="margin-top:16px">{WARN}</div>
<div class="prose" style="margin-top:20px"><h2>What the calculator adds up</h2>
<ul><li><b>Duty:</b> the general rate for the code. Percentages apply to the customs value (usually the price paid, excluding international freight and insurance). Specific rates such as cents per kilogram apply to the quantity.</li>
<li><b>Merchandise processing fee (MPF):</b> {MPF['rate']}% of the value on formal entries (over $2,500), at least ${MPF['min']:.2f} and at most ${MPF['max']:.2f} in {MPF['fy']}.</li>
<li><b>Harbor maintenance fee (HMF):</b> {HMF}% of the value for goods arriving by ship at U.S. ports.</li></ul>
<p>Not included: Chapter 99 additional duties, antidumping and countervailing duties, excise taxes, broker fees and state taxes.</p>
<p><a href="{tool}">Don’t know the code? Search the HTS</a></p>
{page_notes.IMPORT_DUTY}</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>{CALC_JS}
<script>(function(){{var F=document.getElementById('dc'),O=document.getElementById('dco'),Dd=document.getElementById('dcd'),rate='';
function find(){{var c=F.code.value.replace(/[^0-9]/g,'');if(c.length<8){{Dd.textContent='Enter at least 8 digits.';rate='';LAD.duty(F,rate,O);return;}}
fetch('/data/hts/ch/'+c.slice(0,2)+'.json').then(function(r){{return r.json();}}).then(function(rows){{var best=null;rows.forEach(function(r){{var k=r[0].replace(/\\./g,'');if(c.indexOf(k)===0&&k.length>=8&&(r[3]||r[8]))if(!best||k.length>best[0].replace(/\\./g,'').length)best=r;}});
if(!best){{Dd.textContent='No rated line found for that code.';rate='';}}else{{rate=best[3];Dd.innerHTML='<a href="/hts/'+c.slice(0,4)+'/#h'+best[0].replace(/\\./g,'')+'">'+best[0]+'</a>: '+best[2].replace(/</g,'&lt;')+(best[7].length?' <b>Note: '+best[7].join(' ').replace(/</g,'&lt;')+'</b>':'');}}
history.replaceState(null,'','?code='+c);LAD.duty(F,rate,O);}}).catch(function(){{Dd.textContent='Could not load that chapter.';}});}}
document.getElementById('dcl').addEventListener('click',find);F.code.addEventListener('change',find);F.addEventListener('input',function(ev){{if(ev.target.name!=='code')LAD.duty(F,rate,O);}});
F.addEventListener('submit',function(ev){{ev.preventDefault();find();}});var p=new URLSearchParams(location.search).get('code');if(p){{F.code.value=p;find();}}else LAD.duty(F,rate,O);}})();</script>"""
    pages[url] = page(url, "U.S. Import Duty Calculator: duty, MPF and HMF by HTS code | LoadAndDuty",
                      f"Free U.S. import duty calculator: duty from the {meta['release']} plus merchandise processing fee and harbor maintenance fee.", body, tool)


    # ---- hub of common imports, linking into the heading pages
    POPULAR = [
        ("Furniture and home", [("9403", "Furniture (beds, tables, cabinets)"), ("9401", "Seats and chairs"), ("9404", "Mattresses and bedding"), ("9405", "Lamps and lighting"), ("6302", "Bed, table and kitchen linen"), ("6911", "Porcelain tableware")]),
        ("Electronics", [("8471", "Computers and laptops"), ("8517", "Phones and network equipment"), ("8528", "Monitors and TVs"), ("8518", "Speakers, headphones and microphones"), ("8504", "Power supplies and transformers"), ("8541", "Solar cells and semiconductors")]),
        ("Clothing and shoes", [("6109", "T-shirts, knitted"), ("6110", "Sweaters and pullovers"), ("6203", "Men’s suits, trousers and shorts"), ("6204", "Women’s suits, dresses and skirts"), ("6403", "Leather footwear"), ("4202", "Bags, luggage and cases")]),
        ("Vehicles and parts", [("8703", "Cars"), ("8708", "Car parts and accessories"), ("8711", "Motorcycles and e-bikes with motors"), ("8712", "Bicycles"), ("4011", "New rubber tires"), ("8507", "Batteries")]),
        ("Machinery and tools", [("8481", "Valves and taps"), ("8467", "Power tools"), ("8414", "Pumps, fans and compressors"), ("8415", "Air conditioners"), ("8418", "Refrigerators and freezers"), ("8450", "Washing machines")]),
        ("Toys, sports and personal", [("9503", "Toys"), ("9506", "Sports and fitness equipment"), ("3304", "Cosmetics and skin care"), ("9004", "Sunglasses and spectacles"), ("7113", "Jewelry")]),
        ("Building materials", [("6907", "Ceramic tiles"), ("7208", "Steel sheet, hot-rolled"), ("7610", "Aluminum structures"), ("4418", "Wooden doors, windows and builders’ joinery"), ("3925", "Plastic building parts")]),
    ]
    heads = {h[0][0]: h for hs in hall.values() for h in hs}
    def rate_of(code):
        h = heads.get(code)
        if not h:
            return None
        def key(x):
            if x == "Free":
                return 0.0
            try:
                return float(x.rstrip("%")) if x.endswith("%") else 999.0
            except ValueError:
                return 999.0
        g = sorted({r[3] for r in h[1] if r[3]}, key=key)
        if not g:
            return None
        if len(g) == 1:
            return g[0]
        simple = [x for x in g if key(x) < 999]
        return f"{simple[0]} to {simple[-1]}" if len(simple) >= 2 else f"{len(g)} different rates"
    secs = ""
    for title, items in POPULAR:
        lis = "".join(f'<li><a href="/hts/{c}/"><b>{c}</b> {e(n)}</a>{f" <span class=note>General duty: {e(rate_of(c))}</span>" if rate_of(c) else ""}</li>' for c, n in items if c in heads)
        secs += f"<h2>{e(title)}</h2><ul class=hl>{lis}</ul>"
    pu = "/hts/popular-imports/"
    body = intro("HTS codes for common imports", f"Quick links to the tariff headings for products most often imported into the United States, with the general duty rate range for each. Rates from the {rel}.", crumbs + [(pu, "Common imports")])
    body += f"""{CSS}<section><div class="wrap">{secs}<div style="margin-top:20px">{WARN}</div>
<p class="note">A heading groups many products; the exact 10-digit line, and so the duty, depends on material, use and other details. Open the heading to find your line.</p></div></section>"""
    pages[pu] = page(pu, "HTS Codes for Common Imports: furniture, electronics, clothing, auto parts | LoadAndDuty",
                     "HTS headings and U.S. general duty rates for commonly imported products: furniture, laptops, phones, clothing, shoes, car parts, bicycles, toys and building materials.", body, tool)
    # ---- chapter and heading pages
    chs = list(chapters)
    for i, ch in enumerate(chs):
        hs = hall[ch]
        cu = f"/hts/chapter-{ch}/"
        first, last = (hs[0][0][0], hs[-1][0][0]) if hs else ("", "")
        nav = (f'<p>{f"<a href=/hts/chapter-{chs[i-1]}/>Chapter {int(chs[i-1])}</a>" if i else ""}'
               f'{" · " if i and i < len(chs) - 1 else ""}{f"<a href=/hts/chapter-{chs[i+1]}/>Chapter {int(chs[i+1])}</a>" if i < len(chs) - 1 else ""}</p>')
        lis = "".join(f'<li><a href="/hts/{h[0][0]}/"><b>{h[0][0]}</b></a> {e(short(h[0][2], 160))}</li>' for h in hs)
        body = intro(f"HTS Chapter {int(ch)}", f"Headings {first}–{last} of the U.S. Harmonized Tariff Schedule, {rel}.", crumbs + [(cu, f"Chapter {int(ch)}")])
        body += f"""{CSS}<section><div class="wrap">{chapter_summary(ch, hs, e)}{nav}
<p class="note">Source: U.S. International Trade Commission, Harmonized Tariff Schedule ({rel}), public domain. <a href="/guides/find-hts-code-import-duty/">How to find the right HTS code</a></p></div></section>"""
        lead = short(hs[0][0][2], 60) if hs else ""
        pages[cu] = page(cu, f"HTS Chapter {int(ch)}: headings {first}–{last}{', ' + lead if lead else ''} | LoadAndDuty",
                         f"U.S. HTS Chapter {int(ch)}, headings {first} to {last}, with links to duty rates for every tariff line.", body, tool)

        ch_rates = [v for _, rows in hs for v in (_adval(r[3]) for r in rate_lines(rows)) if v is not None]
        for hi, (h, rows) in enumerate(hs):
            hu = f"/hts/{h[0]}/"
            rated = [r for r in rows if r[3] or r[8]]
            trs = f'<tr class="h" id="h{h[0]}"><td class="c">{h[0]}</td><td colspan="5">{e(h[2])}</td></tr>'
            for r in rows:
                pad = max(0, r[1]) * 14
                notes = f'<span class="n">{e(" ".join(r[7]))}</span>' if r[7] else ""
                trs += (f'<tr id="h{r[0].replace(".", "")}"><td class="c">{r[0]}</td><td style="padding-left:{10 + pad}px">{e(r[2])}{notes}</td><td>{e(r[6])}</td>'
                        f'<td class="r">{e(r[3]) or ("" if r[8] else "")}</td><td>{e(r[4])}</td><td class="r">{e(r[5])}</td></tr>')
            stat = {r[0][:10] for r in rows if len(r[0]) == 13}
            d10 = {r[0]: r[2] for r in rows if len(r[0]) == 10}
            lab = lambda r: short((short(d10[r[0][:10]], 30) + " – " if len(r[0]) == 13 and len(r[2]) < 25 and r[0][:10] in d10 else "") + r[2], 60)
            opts = "".join(f'<option value="{e(r[3])}">{r[0]} {e(lab(r))}</option>' for r in rated
                           if r[3] and (len(r[0]) == 13 or (len(r[0]) == 10 and r[0] not in stat)))
            calc = ""
            if opts:
                calc = calc_form(f'<label class="f">Tariff line<select name="line">{opts}</select></label>') + CALC_JS + \
                    """<script>(function(){var F=document.getElementById('dc'),O=document.getElementById('dco');function go(){LAD.duty(F,F.line.value,O);}
F.addEventListener('input',go);F.addEventListener('change',go);var h=location.hash.slice(2);if(h){[].forEach.call(F.line.options,function(o,i){if(o.text.replace(/\\./g,'').indexOf(h)===0)F.line.selectedIndex=i;});}go();})();</script>"""
            prev = hs[hi - 1][0][0] if hi else None
            nxt = hs[hi + 1][0][0] if hi < len(hs) - 1 else None
            nav = " · ".join(x for x in [f'<a href="/hts/{prev}/">{prev}</a>' if prev else "", f'<a href="{cu}">Chapter {int(ch)}</a>', f'<a href="/hts/{nxt}/">{nxt}</a>' if nxt else ""] if x)
            body = intro(f"HTS {h[0]}: {short(h[2], 90)}", f"U.S. duty rates for heading {h[0]}, {rel}. {len(rated)} rated tariff lines.",
                         crumbs + [(cu, f"Chapter {int(ch)}"), (hu, h[0])])
            body += f"""{CSS}<section><div class="wrap">{page_notes.heading(h[0])}{heading_summary(h[0], rows, ch, ch_rates)}<div class="tablewrap"><table class="hts"><thead><tr><th>Code</th><th>Description</th><th>Unit</th><th>General</th><th>Special</th><th>Column 2</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note" style="margin-top:8px">Special rates apply under the trade programs whose codes are listed in brackets (for example A for GSP, AU for Australia, S and S+ for USMCA). Statistical (10-digit) lines use the rate of the 8-digit line above them.</p>
<p>{nav}</p></div></section>
{f'<section style="padding-top:0"><div class="wrap">{calc}<div style="margin-top:16px">{WARN}</div></div></section>' if calc else ''}
{pga.section(h[0], cpsc)}
{uk_compare.section(h[0], rows, uk)}
{world_compare.section(h[0], uk_compare.us_rates_by_hs6(rows), world or {})}
<section style="padding-top:0"><div class="wrap"><p class="note">Source: U.S. International Trade Commission, Harmonized Tariff Schedule ({rel}), public domain. <a href="{tool}">Search all HTS codes</a></p>
<p><a href="/guides/find-hts-code-import-duty/">How to find the right HTS code</a> · <a href="/import-duty-calculator/">Import duty calculator</a> · <a href="/guides/how-to-import-into-the-us/">How to import into the U.S.</a> · <a href="/hts/popular-imports/">HTS codes for common imports</a></p></div></section>"""
            g = sorted({r[3] for r in rated if r[3]})
            gtxt = (g[0] if len(g) == 1 else f"{len(g)} rates") if g else "see lines"
            pages[hu] = page(hu, f"HTS {h[0]}: {short(h[2], 55)} – duty rate | LoadAndDuty",
                             f"HTS heading {h[0]} ({short(h[2], 80)}): U.S. general duty {gtxt}, special and Column 2 rates for every tariff line, plus a duty calculator" + (" and the UK import duty for the same goods." if uk and h[0] in uk.get("headings", {}) else "."), body, tool)
    return meta

"""Free tools that run on app.loadandduty.com (the LoadAndDuty app) with a small daily allowance per visitor:
the home-page HS code search box (10 searches a day, 1 with an AI review), the container loading calculator
(3 plans a day, one container or truck, up to 20 cargo lines) and the landed cost calculator (3 a day; US, EU, UK
and Türkiye). No account is needed; the app is for teams that want no limits.
"""
from html import escape as e

API = "https://app.loadandduty.com"
APP_URL = "https://app.loadandduty.com/login"
LEFT = {"search": "free searches", "ai": "AI reviews", "consol": "free load plans", "landed": "free calculations"}

# shared by the three tools: call the API, show what is left today, explain the limit
JS_API = r"""
var API='%s',APP='%s';
function post(path,body){return fetch(API+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 .then(function(r){return r.json().then(function(j){j._status=r.status;return j;});});}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
var WHAT={search:'free searches',ai:'free AI review',consol:'free load plans',landed:'free calculations'};
function limitBox(j){signup(j.kind);return '<div class="limit"><b>You have used today’s '+(WHAT[j.kind]||'free allowance')+'.</b> It resets at midnight UTC. '+
 '<a href="#" class="btn" onclick="LADsignup(\''+(j.kind||'')+'\');return false">Create a free account</a></div>';}
// sign-up dialog: shown when today's free allowance is used up
function signup(kind){var d=document.getElementById('su');if(!d){d=document.createElement('dialog');d.id='su';d.className='su';d.setAttribute('aria-labelledby','su-h');
 d.innerHTML='<form method="dialog" class="su-x"><button aria-label="Close">×</button></form><h2 id="su-h"></h2><p class="su-sub">Create a free account to keep going: <b>the app is free during the beta</b>, no card needed.</p>'+
 '<ul class="su-list"><li>Unlimited HS code search, 200 AI reviews a month with reasoning</li><li>Load plans across several containers and trucks, Excel packing lists, PDF reports</li><li>Landed cost quotes, document checks and job files for your team</li></ul>'+
 '<form id="su-f" novalidate><label>Your name<input name="name" autocomplete="name" required></label><label>Email<input name="email" type="email" autocomplete="email" required></label>'+
 '<label>Password<input name="password" type="password" autocomplete="new-password" minlength="8" required><small>At least 8 characters.</small></label>'+
 '<p class="su-err" role="alert" hidden></p><button class="btn" type="submit">Create free account</button></form>'+
 '<p class="su-foot">Already have an account? <a href="'+APP+'">Sign in</a> · <a href="/pricing/">Beta limits and pricing</a><br>By creating an account you agree to our <a href="/privacy/">Privacy Policy</a>.</p>';
 document.body.appendChild(d);var f=d.querySelector('#su-f');
 f.addEventListener('submit',function(e){e.preventDefault();var er=d.querySelector('.su-err'),b=f.querySelector('button');er.hidden=true;
  var miss=[].slice.call(f.elements).filter(function(x){return x.name&&!x.value.trim();})[0];if(miss){miss.focus();return;}
  b.disabled=true;b.textContent='Creating your account…';
  post('/pub/signup',{name:f.name.value,email:f.email.value,password:f.password.value}).then(function(j){
   if(j.ok&&j.next){location.href=j.next;return;}er.textContent=j.error||'Something went wrong.';er.hidden=false;b.disabled=false;b.textContent='Create free account';})
  .catch(function(){er.textContent='The service could not be reached. Please try again.';er.hidden=false;b.disabled=false;b.textContent='Create free account';});});}
 d.querySelector('#su-h').textContent=kind&&WHAT[kind]?'You have used today’s '+WHAT[kind]:'Try LoadAndDuty free';
 if(!d.open)d.showModal();setTimeout(function(){d.querySelector('[name=name]').focus();},50);}
window.LADsignup=signup;
function failBox(){return '<div class="limit"><b>The service could not be reached.</b> Please try again in a minute.</div>';}
""" % (API, APP_URL)

PALETTE = ["#F0401F", "#0C9EFF", "#0FA968", "#FFB000", "#7A3CFF", "#FF2E8A", "#00B5A5", "#FF7A1A", "#4F46E5", "#6CC417"]


def ask_box():
    """The HS code search 'prompt' at the top of the home page."""
    mk = "".join(f'<label class="chip"><input type="checkbox" name="m" value="{k}"{" checked" if k in ("US", "EU", "UK") else ""}><span>{e(n)}</span></label>'
                 for k, n in (("US", "United States"), ("EU", "European Union"), ("UK", "United Kingdom"), ("TR", "Türkiye"),
                              ("CA", "Canada"), ("MX", "Mexico"), ("CN", "China"), ("JP", "Japan")))
    return f"""<form class="ask" id="ask" role="search" autocomplete="off">
<label class="sr" for="askq">Describe the product or type a code</label>
<textarea id="askq" name="q" rows="2" maxlength="300" placeholder="Describe your product in plain words, e.g. “men’s knitted cotton T-shirt” or “wooden dining table”, or type a code like 9403.60"></textarea>
<div class="ask-bar"><label class="ai"><input type="checkbox" name="ai"> <span>AI review with reasoning</span> <small id="aileft">1 free a day</small></label>
<button class="btn" type="submit">Find HS codes</button></div>
<details class="mk"><summary>Duty rates for: <span id="mklist">United States, European Union, United Kingdom</span></summary><div class="chips">{mk}</div><p class="note">Up to four markets.</p></details>
</form>
<p class="ask-left" id="askleft">10 free searches a day, no account needed.</p>"""


def pricing(pages, page, intro, others, checked):
    url = "/pricing/"
    beta = ("Beta", "$0", "Everything in the app, free while the beta lasts",
            ["Up to 3 users", "200 AI reviews a month (40 a day) and 50 document checks a month",
             "Unlimited code search, landed cost and job files; 3,000 automatic load placements a month",
             "Invoice line checks, tariff change alerts, PDF load reports"], "Create a free account", "signup")
    later = [("Starter", "$29", "For one-person brokerages and importers", ["1 user", "100 AI reviews and 30 document checks a month"]),
             ("Professional", "$79", "For small teams and forwarders", ["5 users", "500 AI reviews and 150 document checks a month"]),
             ("Business", "$199", "For offices with several branches", ["15 users", "2,000 AI reviews and 600 document checks a month"])]
    free = ("Website tools", "$0", "No account needed", ["10 HS code searches a day, 1 with AI review", "3 load plans and 3 landed cost calculations a day"], "Use the tools", "/")
    card = lambda n, pr, d, feats, b, href, best=False: (f'''<section class="pcard{" best" if best else ""}"><h3>{e(n)}</h3><p class="pd">{e(d)}</p><div class="pp">{e(pr)}<span>{"" if pr == "$0" else " / month"}</span></div>
<ul>{"".join(f"<li>{e(x)}</li>" for x in feats)}</ul>{f'<a class="btn" href="#" onclick="LADsignup();return false">{e(b)}</a>' if href == "signup" else f'<a class="btn ghost" href="{href}">{e(b)}</a>'}</section>''')  # noqa: E731
    cards = card(*beta, best=True) + card(*free)
    after = "".join(f'<section class="pcard"><h3>{e(n)}</h3><p class="pd">{e(d)}</p><div class="pp">{e(pr)}<span> / month</span></div><ul>{"".join(f"<li>{e(x)}</li>" for x in feats)}</ul></section>' for n, pr, d, feats in later)
    body = intro("Pricing", "The LoadAndDuty app is in an open beta: every account is free while it lasts, with the monthly limits below. No card needed.",
                 [("/", "LoadAndDuty"), (url, "Pricing")])
    body += f"""<section><div class="wrap"><div class="pgrid">{cards}</div>
<h2 style="margin-top:32px">Planned plans after the beta</h2>
<p class="sub">These are the prices we plan to charge when the beta ends. We will email every account at least 30 days before any fee applies, and the free plan stays.</p>
<div class="pgrid">{after}</div>
<p class="note" style="margin-top:14px">Prices in U.S. dollars, before any VAT that applies. Pay yearly and get two months free.</p></div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose"><h2>Questions</h2>
<h3>What counts as an AI review?</h3><p>Each product description the AI reads against the tariff notes and explains, on its own or as a line of an invoice. Searching codes without the AI review is unlimited in the app.</p>
<h3>What counts as a document check?</h3><p>Each document read when you compare an invoice, packing list, bill of lading or certificate of origin with the others.</p>
<h3>Why are there limits in the beta?</h3><p>AI reviews and document checks cost us money per use, and automatic load placement takes heavy computing. The limits keep the beta free for everyone; if you need more, write to us.</p>
<h3>Are my files private?</h3><p>Yes. Each company has its own space: files, documents, decisions and users are only visible to your team.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Free tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_API}}})();</script>"""
    pages[url] = page(url, "Pricing: LoadAndDuty is free during the beta",
                      "The LoadAndDuty app is free during its open beta: HS code classification with AI reviews, container load planning, landed cost and document checks. No card needed.",
                      body, url)


ASK_JS = r"""<script>(function(){""" + JS_API + r"""
var F=document.getElementById('ask'),O=document.getElementById('askout'),L=document.getElementById('askleft'),AL=document.getElementById('aileft');
var NAME={US:'United States (HTS)',EU:'European Union (TARIC)',UK:'United Kingdom',TR:'Türkiye (GTİP)',CA:'Canada',MX:'Mexico',CN:'China',JP:'Japan'};
function duty(m,d){d=d||{};var v=m==='US'?d.general:m==='TR'?d.du:(d.duty||d.mfn||d.general||d.igi||'');if(typeof v==='number')v=v+'%';return v||'–';}
function left(x){if(!x)return;L.textContent=x.search+' of 10 free searches left today'+(x.ai?'':' · AI review used for today')+'.';AL.textContent=x.ai?'1 free a day':'used today';
 F.ai.disabled=!x.ai;if(!x.ai)F.ai.checked=false;}
function mks(){var m=[].slice.call(F.querySelectorAll('[name=m]:checked')).map(function(c){return c.value;});
 document.getElementById('mklist').textContent=m.map(function(k){return NAME[k].split(' (')[0];}).join(', ')||'United States';return m;}
F.addEventListener('change',function(ev){if(ev.target.name==='m'){var c=F.querySelectorAll('[name=m]:checked');if(c.length>4)ev.target.checked=false;mks();}});
F.q.addEventListener('keydown',function(ev){if(ev.key==='Enter'&&!ev.shiftKey){ev.preventDefault();F.requestSubmit();}});
fetch(API+'/pub/limits').then(function(r){return r.json();}).then(function(j){left(j.left);}).catch(function(){});
F.addEventListener('submit',function(ev){ev.preventDefault();var q=F.q.value.trim();if(q.length<2){F.q.focus();return;}
 var b=F.querySelector('button[type=submit]');b.disabled=true;b.textContent=F.ai.checked?'Reviewing…':'Searching…';
 O.innerHTML='<div class="ask-res"><p class="note">'+(F.ai.checked?'The AI is reading the tariff notes; this takes about 15 seconds.':'Searching the tariff schedules…')+'</p></div>';
 post('/pub/search',{q:q,ai:F.ai.checked,markets:mks()}).then(function(j){
  b.disabled=false;b.textContent='Find HS codes';left(j.left);
  if(j.error==='limit'){O.innerHTML=limitBox(j);return;}if(j.error){O.innerHTML='<div class="limit">'+esc(j.message||'Something went wrong.')+'</div>';return;}
  var h='<div class="ask-res">';
  if(j.review){var r=j.review;h+='<div class="review"><div class="rv-h"><b>AI review</b><span class="code">HS '+esc(r.hs6||'–')+'</span>'+(r.us_code?'<span class="code">US '+esc(r.us_code)+'</span>':'')+
   (r.confidence!=null?'<span class="conf">'+(typeof r.confidence==='number'?Math.round(r.confidence*100)+'%':esc(r.confidence))+' confidence</span>':'')+'</div><p>'+esc(r.reasoning||'')+'</p>'+
   (r.questions&&r.questions.length?'<p class="note"><b>To be sure, check:</b> '+r.questions.map(esc).join(' · ')+'</p>':'')+'</div>';}
  else if(j.ai_failed)h+='<p class="note">The AI review is not available right now; the search results are below.</p>';
  if(!j.candidates.length)h+='<p>No matching tariff lines. Try other words: the material, what it is used for and how it is made.</p>';
  j.candidates.forEach(function(c){h+='<section class="cand"><div class="cand-h"><span class="code">HS '+esc(c.hs6)+'</span> '+esc(c.heading)+'</div><div class="cand-g">';
   Object.keys(c.lines).forEach(function(m){h+='<div><h4>'+esc(NAME[m]||m)+'</h4>';c.lines[m].forEach(function(l){
    h+='<div class="ln"><code>'+esc(l.code)+'</code><span>'+esc(l.desc)+'</span><b>'+esc(duty(m,l.duty))+'</b>'+
     (m==='US'?'<a href="/import-duty-calculator/?code='+encodeURIComponent(l.code)+'">Duty</a>':(['EU','UK','TR'].indexOf(m)>=0?'<a href="/landed-cost-calculator/?market='+m+'&code='+encodeURIComponent(l.code)+'">Landed cost</a>':''))+'</div>';});
    h+='</div>';});h+='</div></section>';});
  h+='<div class="upsell"><b>Classifying whole invoices?</b> The LoadAndDuty app checks every line of an invoice, keeps a record of each decision and has no daily limit. <a href="'+APP+'">Open the app</a></div></div>';
  O.innerHTML=h;O.scrollIntoView({behavior:'smooth',block:'start'});
 }).catch(function(){b.disabled=false;b.textContent='Find HS codes';O.innerHTML=failBox();});});
})();</script>"""


# ---------------------------------------------------------------- container loading calculator
EQUIP = [("20GP", "20′ standard container"), ("40GP", "40′ standard container"), ("40HC", "40′ high cube container"),
         ("TRL136", "13.6 m curtainsider trailer"), ("MEGA", "13.6 m mega trailer"), ("TRK77", "7.7 m box truck")]


def container(pages, page, intro, others, checked):
    url = "/container-loading-calculator/"
    row = ('<div class="row lrow"><label class="f">Name<input name="s" placeholder="e.g. Cartons A" maxlength="40"></label>'
           '<label class="f"><span data-imp="Length (in)" data-met="Length (cm)">Length (cm)</span><input name="l" inputmode="decimal"></label>'
           '<label class="f"><span data-imp="Width (in)" data-met="Width (cm)">Width (cm)</span><input name="w" inputmode="decimal"></label>'
           '<label class="f"><span data-imp="Height (in)" data-met="Height (cm)">Height (cm)</span><input name="h" inputmode="decimal"></label>'
           '<label class="f"><span data-imp="Weight each (lb)" data-met="Weight each (kg)">Weight each (kg)</span><input name="kg" inputmode="decimal"></label>'
           '<label class="f">Quantity<input name="q" inputmode="numeric" value="1"></label>'
           '<label class="f stk"><input type="checkbox" name="st" checked> Stackable</label>'
           '<button type="button" class="del" aria-label="Remove this line">×</button></div>')
    opts = "".join(f'<option value="{k}"{" selected" if k == "40HC" else ""}>{e(n)}</option>' for k, n in EQUIP)
    body = intro("Container loading calculator",
                 "Enter your cartons, crates or pallets and get the tightest load plan for a 20′ or 40′ container or a truck, drawn in 3D, "
                 "with how full it gets and what doesn’t fit. Free for 3 plans a day, no account needed.",
                 [("/", "LoadAndDuty"), (url, "Container loading calculator")])
    pal = ",".join(f"'{c}'" for c in PALETTE)
    body += f"""<section><div class="wrap">
<div class="panel"><div class="lhead"><h2>Your cargo</h2><div class="units" role="group" aria-label="Units"><button type="button" data-u="met" aria-pressed="true">Centimeters and kilograms</button><button type="button" data-u="imp" aria-pressed="false">Inches and pounds</button></div></div>
<div class="rows" id="rows">{row}</div><template id="tpl">{row}</template>
<div class="lfoot"><button type="button" class="btn ghost" id="add">Add another size</button><span class="note" id="cnt">Up to 20 sizes and 300 pieces.</span>
<label class="f eq">Load into<select id="eq">{opts}</select></label><button type="button" class="btn" id="go">Plan the load</button></div>
<p class="note" id="lleft">3 free plans a day.</p></div>
<div id="out" aria-live="polite"></div>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How the plan is made</h2>
<ul><li>Pieces are placed from the front wall toward the doors, lowest first, turning them on the floor where that fits better. Larger, heavier pieces go first.</li>
<li>A piece only goes on top of others when at least 80% of its base rests on stackable pieces. Pieces marked not stackable get nothing on top.</li>
<li>The plan keeps to the payload of the container or truck and warns when the centre of gravity is far from the middle.</li>
<li>Inside sizes are typical: 20′ 5.89 × 2.35 × 2.39 m, 40′ 12.03 × 2.35 × 2.39 m, 40′ high cube 12.03 × 2.35 × 2.69 m. Shipping lines’ boxes differ by a few centimeters.</li></ul>
<p class="note">A plan for estimating space and cost. Loading crews also decide by weight distribution, fragility and lashing. Last checked {checked}.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_API}
var U='met',PAL=[{pal}],R=document.getElementById('rows'),T=document.getElementById('tpl'),O=document.getElementById('out');
function $(i){{return document.getElementById(i);}}
function num(x){{x=String(x||'').replace(/,/g,'').trim();if(x==='')return null;var n=parseFloat(x);return isFinite(n)&&n>=0?n:NaN;}}
function fmt(n,d){{return n.toLocaleString('en-US',{{minimumFractionDigits:d||0,maximumFractionDigits:d||0}});}}
document.querySelectorAll('.units button').forEach(function(b){{b.onclick=function(){{U=b.dataset.u;document.querySelectorAll('.units button').forEach(function(x){{x.setAttribute('aria-pressed',x===b);}});
 document.querySelectorAll('[data-imp]').forEach(function(el){{el.textContent=el.dataset[U];}});}};}});
function wire(){{R.querySelectorAll('.del').forEach(function(b){{b.onclick=function(){{if(R.children.length>1)b.parentNode.remove();count();}};}});
 R.querySelectorAll('[data-imp]').forEach(function(el){{el.textContent=el.dataset[U];}});}}
function count(){{$('add').disabled=R.children.length>=20;}}
$('add').onclick=function(){{if(R.children.length<20){{R.appendChild(T.content.cloneNode(true));wire();count();R.lastElementChild.querySelector('input').focus();}}}};
function lines(){{var k=U==='met'?1:2.54,kk=U==='met'?1:0.453592,out=[],bad=0;
 R.querySelectorAll('.row').forEach(function(r,i){{var g=function(n){{return num(r.querySelector('[name='+n+']').value);}};var l=g('l'),w=g('w'),h=g('h'),kg=g('kg'),q=g('q');
  if(l===null&&w===null&&h===null)return;if(!(l>0&&w>0&&h>0)||isNaN(kg)||!(q>0)){{bad++;return;}}
  out.push({{shipper:r.querySelector('[name=s]').value.trim()||('Size '+(i+1)),l:l*k,w:w*k,h:h*k,kg:(kg||0)*kk,qty:Math.round(q),stack:r.querySelector('[name=st]').checked?'yes':'no'}});}});
 return bad?null:out;}}
// 3D drawing: an isometric SVG, boxes painted back to front
function iso(x,y,z){{return [x*0.866-y*0.866, -z+(x+y)*0.5];}}
function draw(eq,boxes,col){{var Lc=eq.L,Wc=eq.W,Hc=eq.H,P=[];
 function poly(pts,fill,stroke,w){{return '<polygon points="'+pts.map(function(p){{var q=iso(p[0],p[1],p[2]);return q[0].toFixed(1)+','+q[1].toFixed(1);}}).join(' ')+'" fill="'+fill+'" stroke="'+(stroke||'#1F2230')+'" stroke-width="'+(w||1.2)+'" stroke-linejoin="round"/>';}}
 function shade(hex,f){{var n=parseInt(hex.slice(1),16),r=n>>16,g=n>>8&255,b=n&255;function c(v){{return Math.max(0,Math.min(255,Math.round(f>0?v+(255-v)*f:v*(1+f))));}}return 'rgb('+c(r)+','+c(g)+','+c(b)+')';}}
 // container: floor and the two far walls, then boxes, then the near frame
 var s='';s+=poly([[0,0,0],[Lc,0,0],[Lc,Wc,0],[0,Wc,0]],'#EEF2F8','#9AA6BA',1.5);
 s+=poly([[0,0,0],[0,Wc,0],[0,Wc,Hc],[0,0,Hc]],'#DCE3EE','#9AA6BA',1.5);s+=poly([[0,0,0],[Lc,0,0],[Lc,0,Hc],[0,0,Hc]],'#E4E9F2','#9AA6BA',1.5);
 boxes.slice().sort(function(a,b){{return (a.x+a.y+a.z)-(b.x+b.y+b.z)||a.z-b.z;}}).forEach(function(b){{var c=col(b),x=b.x,y=b.y,z=b.z,X=x+b.L,Y=y+b.W,Z=z+b.H;
  s+=poly([[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],shade(c,-0.05));s+=poly([[X,y,z],[X,Y,z],[X,Y,Z],[X,y,Z]],shade(c,-0.2));s+=poly([[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]],shade(c,0.18));}});
 var fr=[[[Lc,Wc,0],[Lc,Wc,Hc]],[[0,Wc,0],[0,Wc,Hc]],[[Lc,0,0],[Lc,0,Hc]],[[0,Wc,Hc],[Lc,Wc,Hc]],[[Lc,0,Hc],[Lc,Wc,Hc]],[[0,0,Hc],[Lc,0,Hc]],[[0,0,Hc],[0,Wc,Hc]],[[0,Wc,0],[Lc,Wc,0]],[[Lc,0,0],[Lc,Wc,0]]];
 fr.forEach(function(l){{var a=iso.apply(null,l[0]),b=iso.apply(null,l[1]);s+='<line x1="'+a[0].toFixed(1)+'" y1="'+a[1].toFixed(1)+'" x2="'+b[0].toFixed(1)+'" y2="'+b[1].toFixed(1)+'" stroke="#2A2D36" stroke-width="3" stroke-linecap="round"/>';}});
 var cs=[[0,0,0],[Lc,0,0],[0,Wc,0],[Lc,Wc,0],[0,0,Hc],[Lc,0,Hc],[0,Wc,Hc],[Lc,Wc,Hc]].map(function(p){{return iso(p[0],p[1],p[2]);}});
 var x0=Math.min.apply(null,cs.map(function(p){{return p[0];}}))-10,x1=Math.max.apply(null,cs.map(function(p){{return p[0];}}))+10,y0=Math.min.apply(null,cs.map(function(p){{return p[1];}}))-10,y1=Math.max.apply(null,cs.map(function(p){{return p[1];}}))+10;
 return '<svg class="load3d" viewBox="'+[x0,y0,x1-x0,y1-y0].map(function(v){{return v.toFixed(0);}}).join(' ')+'" role="img" aria-label="Load plan drawing">'+s+'</svg>';}}
function show(j){{var S=j.summary,names={{}};var shippers=S.per_shipper.map(function(p){{return p.shipper;}});
 j.placed.concat(j.unplaced).forEach(function(b){{if(names[b.shipper]==null)names[b.shipper]=Object.keys(names).length;}});
 var col=function(b){{return PAL[names[b.shipper]%PAL.length];}};
 var h='<div class="lres"><div class="lstats"><div><div class="k">Space used</div><div class="v">'+fmt(S.fill_pct,1)+'%</div><div class="bar"><i style="width:'+Math.min(100,S.fill_pct)+'%"></i></div><div class="note">'+fmt(S.used_m3,2)+' of '+fmt(S.volume_m3,1)+' m³</div></div>'+
  '<div><div class="k">Payload used</div><div class="v">'+fmt(S.payload_pct,1)+'%</div><div class="bar"><i style="width:'+Math.min(100,S.payload_pct)+'%"></i></div><div class="note">'+fmt(S.kg,0)+' of '+fmt(j.equipment.kg,0)+' kg</div></div>'+
  '<div><div class="k">Pieces loaded</div><div class="v">'+j.placed.length+'</div><div class="note">'+(j.unplaced.length?'<b class="bad">'+j.unplaced.length+' did not fit</b>':'everything fits')+'</div></div>'+
  '<div><div class="k">Length used</div><div class="v">'+fmt(S.length_used_m,2)+' m</div><div class="note">of '+fmt(j.equipment.L/100,2)+' m</div></div></div>'+
  '<div class="lview"><h3>'+esc(j.equipment.name)+'</h3>'+draw(j.equipment,j.placed,col)+'<div class="legend">'+Object.keys(names).map(function(n){{return '<span><i style="background:'+PAL[names[n]%PAL.length]+'"></i>'+esc(n)+'</span>';}}).join('')+'</div></div>';
 (S.warnings||[]).forEach(function(w){{h+='<p class="note warn">'+esc(w)+'</p>';}});
 if(j.unplaced.length){{var g={{}};j.unplaced.forEach(function(p){{g[p.shipper]=(g[p.shipper]||0)+1;}});h+='<p class="note warn"><b>Did not fit:</b> '+Object.keys(g).map(function(k){{return g[k]+' × '+esc(k);}}).join(', ')+'. Try a larger container, or plan a second one in the app.</p>';}}
 h+='<div class="upsell"><b>Several containers, Excel packing lists, freight split by shipper and a PDF load plan?</b> The LoadAndDuty app plans groupage loads across containers and trucks with no daily limit. <a href="'+APP+'">Open the app</a></div></div>';
 O.innerHTML=h;}}
function left(x){{if(x)$('lleft').textContent=x.consol+' of 3 free plans left today.';}}
fetch(API+'/pub/limits').then(function(r){{return r.json();}}).then(function(j){{left(j.left);}}).catch(function(){{}});
$('go').onclick=function(){{var ls=lines();if(!ls||!ls.length){{O.innerHTML='<div class="limit">Fill in length, width, height and quantity on each line you use.</div>';return;}}
 var b=$('go');b.disabled=true;b.textContent='Planning…';
 post('/pub/consolidate',{{equipment:$('eq').value,lines:ls}}).then(function(j){{b.disabled=false;b.textContent='Plan the load';left(j.left);
  if(j.error==='limit'){{O.innerHTML=limitBox(j);return;}}if(j.error){{O.innerHTML='<div class="limit">'+esc(j.message||j.error)+'</div>';return;}}show(j);O.scrollIntoView({{behavior:'smooth',block:'start'}});}})
 .catch(function(){{b.disabled=false;b.textContent='Plan the load';O.innerHTML=failBox();}});}};
wire();count();}})();</script>"""
    pages[url] = page(url, "Container Loading Calculator: free 3D load plan for 20ft, 40ft and trucks | LoadAndDuty",
                      "Free container loading calculator: enter cartons, crates or pallets and get the tightest 3D load plan for a 20ft, 40ft or 40ft high cube container or a truck, with space and payload used.",
                      body, url)


# ---------------------------------------------------------------- landed cost calculator
EU = [("AT", "Austria"), ("BE", "Belgium"), ("BG", "Bulgaria"), ("HR", "Croatia"), ("CY", "Cyprus"), ("CZ", "Czechia"), ("DK", "Denmark"),
      ("EE", "Estonia"), ("FI", "Finland"), ("FR", "France"), ("DE", "Germany"), ("GR", "Greece"), ("HU", "Hungary"), ("IE", "Ireland"),
      ("IT", "Italy"), ("LV", "Latvia"), ("LT", "Lithuania"), ("LU", "Luxembourg"), ("MT", "Malta"), ("NL", "Netherlands"), ("PL", "Poland"),
      ("PT", "Portugal"), ("RO", "Romania"), ("SK", "Slovakia"), ("SI", "Slovenia"), ("ES", "Spain"), ("SE", "Sweden")]


def landed(pages, page, intro, others, checked):
    url = "/landed-cost-calculator/"
    inc = "".join(f'<option{" selected" if i == "FOB" else ""}>{i}</option>' for i in ("EXW", "FCA", "FOB", "CFR", "CPT", "CIF", "CIP", "DAP", "DPU", "DDP"))
    cur = "".join(f"<option>{c}</option>" for c in ("USD", "EUR", "GBP", "CNY", "JPY", "CHF", "TRY"))
    eu = "".join(f'<option value="{k}"{" selected" if k == "DE" else ""}>{e(n)}</option>' for k, n in EU)
    body = intro("Landed cost calculator",
                 "Duty, import VAT and fees on goods imported into the United States, the European Union, the United Kingdom or Türkiye, "
                 "from the tariff code, the origin and the invoice value. Free for 3 calculations a day.",
                 [("/", "LoadAndDuty"), (url, "Landed cost calculator")])
    body += f"""<section><div class="wrap calc">
<form class="panel" id="lc" autocomplete="off" onsubmit="return false">
<div class="units mk4" role="group" aria-label="Importing into"><button type="button" data-k="US" aria-pressed="true">United States</button><button type="button" data-k="EU" aria-pressed="false">European Union</button><button type="button" data-k="UK" aria-pressed="false">United Kingdom</button><button type="button" data-k="TR" aria-pressed="false">Türkiye</button></div>
<div class="row r2"><label class="f">Tariff code<input name="code" id="code" placeholder="9403.60.80.81"></label><label class="f">Origin<select name="origin" id="origin"><option value="other">General rate</option><option value="pref">Preferential (trade agreement, with proof of origin)</option></select></label></div>
<div class="row r2 only-eu"><label class="f">EU country (for VAT)<select name="country">{eu}</select></label></div>
<div class="row r4"><label class="f">Incoterm<select name="incoterm">{inc}</select></label><label class="f">Currency<select name="currency">{cur}</select></label>
<label class="f">Invoice value<input name="value" inputmode="decimal" placeholder="10000"></label><label class="f">Freight<input name="freight" inputmode="decimal" placeholder="0"></label></div>
<div class="row r4"><label class="f">Insurance<input name="insurance" inputmode="decimal" placeholder="0"></label><label class="f only-us">Additional duties %<input name="add_rate" inputmode="decimal" placeholder="0"></label>
<label class="f only-us stk"><input type="checkbox" name="sea" checked> By sea (HMF)</label><label class="f">Quantity<input name="qty" inputmode="decimal" placeholder="optional"></label></div>
<p class="note only-us">Additional duties: the Section 301 country duty (10% or 12.5% for 60 economies since July 24, 2026) and any Section 232 duty on the product. They depend on origin and product, so type the total that applies.</p>
<button type="button" class="btn" id="go">Calculate</button> <span class="note" id="lleft">3 free calculations a day.</span>
</form>
<aside class="result" aria-live="polite" id="res"><div class="k">Total landed cost</div><div class="v" id="tot">–</div><div id="rows2"></div><p class="msg" id="msg">Enter a tariff code and the invoice value.</p></aside>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>How each market is calculated</h2>
<ul><li><b>United States:</b> duty on the transaction value, without international freight and insurance; the merchandise processing fee (0.3464%, at least $34.58 and at most $670.86 from October 1, 2026) and, by sea, the harbor maintenance fee (0.125%). There is no import VAT.</li>
<li><b>European Union:</b> duty on the CIF value from the TARIC third-country rate, then import VAT at the member state’s standard rate on the CIF value plus duty.</li>
<li><b>United Kingdom:</b> duty from the UK Global Tariff on the CIF value, then import VAT (usually 20%) on the value plus duty.</li>
<li><b>Türkiye:</b> customs duty, additional customs duty (İGV) for non-preferential origin, additional financial charge (EMY) and KDV.</li></ul>
<p class="note">Exchange rates are the Central Bank of the Republic of Türkiye’s daily rates, crossed where needed. Anti-dumping duties, quotas and excise are not included. An estimate for planning; customs makes the final assessment. Last checked {checked}.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(url)}</div></section>
<script>(function(){{{JS_API}
var F=document.getElementById('lc'),M='US',SYM={{USD:'$',EUR:'€',GBP:'£',TRY:'₺'}};
var LBL={{gv:'Customs duty',add:'Additional duties',mpf:'Merchandise processing fee',hmf:'Harbor maintenance fee',vat:'Import VAT',kdv:'VAT (KDV)',igv:'Additional customs duty (İGV)',emy:'Additional financial charge (EMY)'}};
var NOTE={{us_add:'Additional duties (Section 301 country duty, Section 232) depend on origin and product; type the rate that applies.',us_add_set:'The additional duty is the rate you typed; check it against current CBP notices.',
 us_pref:'The preferential rate needs the goods to meet the agreement’s rules of origin.',us_exw:'On EXW, costs up to the port of export belong in the U.S. customs value.',us_not_included:'Anti-dumping and countervailing duties, state sales taxes and broker fees are not included.',
 eu_pref:'The preferential rate needs a valid proof of origin; for some goods it is not zero.',uk_pref:'The preferential rate needs the goods to meet the agreement’s rules of origin.',vat_reclaim:'A VAT-registered importer usually recovers import VAT; it is shown for cash flow.',
 eu_not_included:'Anti-dumping, tariff quotas, agricultural components and excise are not included.',uk_not_included:'Anti-dumping, tariff quotas and excise are not included.',gv_specific:'This line has a specific duty (per kg or unit) that is not included.',
 igv_check:'İGV depends on the country of origin.',pref_proof:'The preferential rate needs a valid proof of origin.',not_included:'Anti-dumping, special consumption tax (ÖTV) and specific duties are not included.',emy_table:'The EMY comes from a table and is left out.'}};
function $(i){{return document.getElementById(i);}}
function fmt(n){{return Number(n||0).toLocaleString('en-US',{{minimumFractionDigits:2,maximumFractionDigits:2}});}}
function setM(k){{M=k;document.querySelectorAll('.mk4 button').forEach(function(b){{b.setAttribute('aria-pressed',b.dataset.k===k);}});
 document.querySelectorAll('.only-us').forEach(function(x){{x.hidden=k!=='US';}});document.querySelectorAll('.only-eu').forEach(function(x){{x.hidden=k!=='EU';}});
 $('code').placeholder={{US:'9403.60.80.81',EU:'9403.60.10',UK:'9403.60.10.00',TR:'9403.60.10.00.00'}}[k];}}
document.querySelectorAll('.mk4 button').forEach(function(b){{b.onclick=function(){{setM(b.dataset.k);}};}});
var qs=new URLSearchParams(location.search);if(qs.get('code'))F.code.value=qs.get('code');setM(['US','EU','UK','TR'].indexOf(qs.get('market'))>=0?qs.get('market'):'US');
function left(x){{if(x)$('lleft').textContent=x.landed+' of 3 free calculations left today.';}}
fetch(API+'/pub/limits').then(function(r){{return r.json();}}).then(function(j){{left(j.left);}}).catch(function(){{}});
$('go').onclick=function(){{if(!F.code.value.trim()||!F.value.value.trim()){{$('msg').textContent='Enter a tariff code and the invoice value.';return;}}
 var b=$('go');b.disabled=true;var body={{market:M}};['code','origin','country','incoterm','currency','value','freight','insurance','add_rate','qty'].forEach(function(n){{body[n]=F[n].value;}});body.sea=F.sea.checked;
 post('/pub/landed',body).then(function(j){{b.disabled=false;left(j.left);
  if(j.error==='limit'){{$('rows2').innerHTML=limitBox(j);$('tot').textContent='–';$('msg').textContent='';return;}}
  if(j.error==='code'){{$('tot').textContent='–';$('rows2').innerHTML='';$('msg').innerHTML='That code is not in the tariff.'+(j.near&&j.near.length?' Did you mean: '+j.near.slice(0,5).map(function(n){{return '<a href="#" data-c="'+esc(n.code)+'">'+esc(n.code)+'</a>';}}).join(', ')+'?':'');return;}}
  if(j.error==='rate'){{$('tot').textContent='–';$('rows2').innerHTML='';$('msg').textContent='No exchange rate for '+j.currency+' today; choose another currency.';return;}}
  if(j.error){{$('msg').textContent='Something went wrong. Please try again.';return;}}
  var c=SYM[j.dcur]||j.dcur+' ';$('tot').innerHTML=c+fmt(j.total);
  var h='<p class="note" style="color:inherit">'+esc(j.line.code)+' · '+esc(j.line.desc)+'</p><dl><dt>'+(j.basis==='fob'?'Customs value (without freight and insurance)':'Customs value (CIF)')+'</dt><dd>'+c+fmt(j.cif)+'</dd>';
  j.rows.forEach(function(r){{if(r.amount||['gv','vat','kdv','mpf'].indexOf(r.key)>=0)h+='<dt>'+esc(LBL[r.key]||r.key)+' ('+r.rate+'%)</dt><dd>'+c+fmt(r.amount)+'</dd>';}});
  h+='<dt><b>Duties, taxes and fees</b></dt><dd><b>'+c+fmt(j.taxes)+'</b></dd>'+(j.per_unit?'<dt>Per unit</dt><dd>'+c+fmt(j.per_unit)+'</dd>':'')+'</dl>';
  $('rows2').innerHTML=h;$('msg').innerHTML=j.notes.map(function(n){{return esc(NOTE[n]||'');}}).filter(Boolean).join(' ')+'<br><a href="'+APP+'">The LoadAndDuty app</a> adds your costs, saves each calculation to a job file and prints a quote for your client.';
 }}).catch(function(){{b.disabled=false;$('rows2').innerHTML=failBox();}});}};
$('res').addEventListener('click',function(ev){{var a=ev.target.closest('[data-c]');if(a){{ev.preventDefault();F.code.value=a.dataset.c;$('go').click();}}}});
}})();</script>"""
    pages[url] = page(url, "Landed Cost Calculator: duty, VAT and fees for the US, EU, UK and Türkiye | LoadAndDuty",
                      "Free landed cost calculator: customs duty, import VAT and fees from the tariff code, origin and invoice value for imports into the United States, the European Union, the United Kingdom and Türkiye.",
                      body, url)

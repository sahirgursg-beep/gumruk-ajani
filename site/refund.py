"""IEEPA tariff refund estimator and guide: /tariff-refund-calculator/."""
import json
from html import escape as e

URL = "/tariff-refund-calculator/"
REVIEWED = "December 1, 2026"
RATE_CORP = 6  # corporate overpayment rate, Oct 1 - Dec 31, 2026 (CBP quarterly notice)
RATE_OTHER = 7  # non-corporate overpayment rate, same quarter

SOURCES = [
    ("U.S. Customs and Border Protection: IEEPA duty refunds", "https://www.cbp.gov/trade/programs-administration/trade-remedies/ieepa-duty-refunds"),
    ("U.S. Customs and Border Protection: ACH Refund enrollment", "https://www.cbp.gov/trade/automated/ach/refund"),
    ("Federal Register: quarterly interest rates for refunds of customs duties, October to December 2026", "https://www.federalregister.gov/d/2026-19292"),
    ("19 CFR 24.36: refunds of excessive duties, with interest", "https://www.ecfr.gov/current/title-19/chapter-I/part-24/section-24.36"),
    ("U.S. Chamber of Commerce: tariff refunds FAQ", "https://www.uschamber.com/economy/tariff-refunds-faq-what-small-businesses-need-to-know-after-supreme-courts-ruling"),
    ("Baker Tilly: latest CBP guidance on IEEPA refunds", "https://www.bakertilly.com/insights/ieepa-refunds"),
]

ROUTES = [
    ("open", "Not liquidated yet",
     "CAPE Phase 1. File a CAPE Declaration in ACE; the refund is paid when CBP liquidates the entry without the IEEPA duties."),
    ("recent", "Liquidated within the last 80 days",
     "CAPE Phase 1. File a CAPE Declaration now: ACE stops accepting an entry once it is more than 80 days past liquidation."),
    ("recon", "Flagged for reconciliation, no reconciliation entry filed",
     "CAPE Phase 2, if the entry is unliquidated or within 80 days of liquidation. It stops being eligible once a Type 09 reconciliation entry is filed."),
    ("protest", "Liquidated 81 to 180 days ago",
     "Outside CAPE Phases 1 and 2. A protest can still be filed within 180 days of liquidation; ask a licensed customs broker or trade attorney before the window closes."),
    ("final", "Liquidated more than 180 days ago",
     "Finally liquidated. CAPE Phase 3 covers these entries only for importers with a Court of International Trade order directing reliquidation. A class action is pending; ask a trade attorney where you stand."),
    ("unsure", "Not sure",
     "Check the liquidation status of each entry in ACE, or ask your customs broker. The status decides which route applies."),
]

JS = r"""
function num(x){x=String(x||'').replace(/[,$\s]/g,'');if(x==='')return null;var n=parseFloat(x);return isFinite(n)&&n>=0?n:NaN;}
function usd(n){return n.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0});}
var F=document.getElementById('rf'),$=function(i){return document.getElementById(i);},R=__ROUTES__;
function iso(d){return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}
var t=new Date();t.setDate(t.getDate()+75);F.elements.to.value=iso(t);
function blank(m){['tot','du','in','dy'].forEach(function(i){$(i).textContent='–';});$('msg').textContent=m;}
function go(){var duty=num(F.elements.duty.value),val=num(F.elements.val.value),pct=num(F.elements.pct.value),rate=num(F.elements.rate.value);
$('route').textContent=R[F.elements.st.value];
if(duty===null&&val!==null&&pct!==null&&!isNaN(val)&&!isNaN(pct))duty=val*pct/100;
if(duty===null)return blank('Enter the IEEPA duties you paid, or the entered value and the IEEPA rate.');
if(isNaN(duty)||rate===null||isNaN(rate))return blank('Check the amounts: use numbers only.');
var a=F.elements.from.value,b=F.elements.to.value,days=null;
if(a&&b){days=Math.round((new Date(b+'T00:00:00')-new Date(a+'T00:00:00'))/864e5);if(days<0)return blank('The refund date is before the deposit date.');}
var int=days===null?0:duty*rate/100*days/365;
$('tot').textContent=usd(duty+int);$('du').textContent=usd(duty);$('in').textContent=days===null?'–':usd(int);$('dy').textContent=days===null?'–':days.toLocaleString('en-US');
$('msg').textContent=days===null?'Add the deposit date to estimate interest.':'Interest is a simple-interest estimate at '+rate+'% a year. CBP calculates the actual amount when it liquidates the entry.';}
F.addEventListener('input',go);F.addEventListener('change',go);go();
"""


def build(pages, page, intro, others):
    routes_json = json.dumps({k: d for k, _, d in ROUTES})
    crumbs = [("/", "LoadAndDuty"), (URL, "IEEPA tariff refund calculator")]
    opts = "".join(f'<option value="{k}">{e(t)}</option>' for k, t, _ in ROUTES)
    rows = "".join(f"<tr><td>{e(t)}</td><td>{e(d)}</td></tr>" for k, t, d in ROUTES if k != "unsure")
    src = "".join(f'<li><a href="{u}" rel="noopener">{e(t)}</a></li>' for t, u in SOURCES)
    body = intro("IEEPA tariff refund calculator",
                 "Estimate the refund and interest on tariffs paid under the International Emergency Economic Powers Act, "
                 "and see which route applies to your entries now that U.S. Customs is paying refunds through its CAPE process.", crumbs)
    body += f"""<section><div class="wrap calc">
<form class="panel" id="rf" novalidate><h2>Your IEEPA duties</h2>
<div class="row r3"><label class="f"><span>IEEPA duties paid ($)</span><input name="duty" inputmode="decimal" autocomplete="off"></label>
<label class="f"><span>or entered value ($)</span><input name="val" inputmode="decimal" autocomplete="off"></label>
<label class="f"><span>× IEEPA rate (%)</span><input name="pct" inputmode="decimal" autocomplete="off"></label></div>
<p class="note" style="margin:10px 0 16px">Use the IEEPA duty lines on your entry summaries (CBP Form 7501) if you have them. Regular duties and Section 232, 301 and 201 duties are not refunded.</p>
<div class="row r3"><label class="f"><span>Date duties were deposited</span><input name="from" type="date"></label>
<label class="f"><span>Expected refund date</span><input name="to" type="date"></label>
<label class="f"><span>Interest rate (% a year)</span><input name="rate" inputmode="decimal" autocomplete="off" value="{RATE_CORP}"></label></div>
<p class="note" style="margin:10px 0 16px">For October to December 2026 the rate on refunds is {RATE_CORP}% for corporations and {RATE_OTHER}% for other importers. It is reset every quarter.</p>
<label class="f"><span>Status of the entry</span><select name="st">{opts}</select></label>
</form>
<aside class="result" aria-live="polite"><div class="k">Estimated refund with interest</div><div class="v" id="tot">–</div><div class="bar"></div>
<dl><dt>IEEPA duties</dt><dd id="du">–</dd><dt>Estimated interest</dt><dd id="in">–</dd><dt>Days of interest</dt><dd id="dy">–</dd></dl>
<p class="msg" id="msg">Enter the IEEPA duties you paid.</p><p class="msg" id="route"></p></aside>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="notice"><p><b>Only the importer of record can claim.</b> Refunds go to the importer of record, or to a customs broker filing on its behalf. If a supplier or carrier passed the tariff on to you in a price, you cannot claim from CBP; check your contract with whoever was the importer.</p></div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="prose">
<h2>Where refunds stand</h2>
<p>On <b>February 20, 2026</b> the U.S. Supreme Court held that the International Emergency Economic Powers Act (IEEPA) does not authorize tariffs. The Court of International Trade then ordered refunds, and U.S. Customs and Border Protection (CBP) built a refund process inside its ACE system called CAPE (Consolidated Administration and Processing of Entries). IEEPA duties had applied to entries from February 4, 2025; importers paid about $166 billion across more than 53 million entries.</p>
<p>By November 5, 2026, CBP had accepted about $138.3 billion in refunds for processing and sent about $128.4 billion to the Treasury for payment. About $737 million was held up because importers had not given CBP bank details for electronic refunds.</p>
<h2>Which route applies to your entries</h2>
<p>CAPE opened in phases, and what you can do depends on whether each entry has liquidated and when.</p>
<div class="tablewrap"><table><thead><tr><th>Entry status</th><th>Route as of {REVIEWED}</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>Phase 1 opened on April 20, 2026, Phase 2 on June 29, 2026 and Phase 3 on October 6, 2026. CBP usually liquidates an entry about 314 days after it is filed, so entries move from one row of this table to the next over time.</p>
<h2>How to request a refund</h2>
<ol><li><b>Check your importer record.</b> The details on CBP Form 5106 must be accurate and complete. Since September 18, 2026 CBP voids importer numbers when it finds they are not.</li>
<li><b>Get an ACE Portal account.</b> Setting one up can take up to six weeks, so start before your entries age out of the 80-day window.</li>
<li><b>Enroll in ACH Refund.</b> CBP pays IEEPA refunds electronically, and missing bank details hold up refunds it has already accepted.</li>
<li><b>List your entries.</b> Collect the entry numbers that carried IEEPA duties and remove the ones CAPE does not take.</li>
<li><b>File a CAPE Declaration.</b> You or your broker upload the entry list in ACE. CBP removes the IEEPA duties, recalculates, adds interest and pays one consolidated refund per importer.</li></ol>
<p>CBP says valid refunds are generally issued 60 to 90 days after it accepts a declaration, unless an entry needs further review.</p>
<h2>What is not refunded</h2>
<ul><li><b>Other tariffs.</b> Section 232 (steel, aluminum, autos and others), Section 301 (China), Section 201, antidumping and countervailing duties, and regular duties were not affected by the ruling.</li>
<li><b>Entries CAPE does not take.</b> CBP’s exclusions have included entries on a drawback claim, entries not filed in ACE, warehouse entry types 21 and 22, and entries whose reconciliation entry has already been filed. Check CBP’s current list before you file.</li>
<li><b>Most finally liquidated entries.</b> Unless a court has ordered them reliquidated, they are outside CAPE for now.</li></ul>
<h2>How interest works</h2>
<p>A refund of customs duties carries interest from the date the duties were deposited until the entry is liquidated or reliquidated. The rate is the Internal Revenue Service overpayment rate, published by CBP every quarter. For October 1 to December 31, 2026 it is {RATE_CORP}% for corporations and {RATE_OTHER}% for other importers. The calculator applies one rate for the whole period as simple interest, so treat its interest figure as a rough estimate.</p>
<h2>If your entries are finally liquidated</h2>
<p>An entry is final once the protest period, 180 days after liquidation, has passed. On October 8, 2026 the Court of International Trade certified a class of importers of record that paid IEEPA duties, and on November 13 it confirmed that the class action paused the two-year deadline to sue for qualifying members. That ruling does not itself order refunds or extend protest deadlines. The government’s appeal of the wider refund orders is still pending. What to do with these entries is a legal question for a trade attorney.</p>
<h2>Refund offers and scams</h2>
<p>Business groups have warned importers about tariff refund scams. A CAPE Declaration is filed in ACE by the importer of record or its own customs broker. Check any firm that contacts you before you share entry data or bank details, and use CBP’s own pages for instructions.</p>
<h2>Sources</h2><ul>{src}</ul>
<p class="note">Last checked {REVIEWED}. The refund process is still changing through court orders and CBP updates. This page is general information and an estimate, not legal, customs or tax advice; CBP decides what is refunded.</p>
</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2>Other tools</h2>{others(URL)}</div></section>
<script>(function(){{{JS.replace("__ROUTES__", routes_json)}}})();</script>"""
    pages[URL] = page(URL, "IEEPA Tariff Refund Calculator: Estimate Your Refund and Interest | LoadAndDuty",
                      "Estimate your IEEPA tariff refund with interest and see which CAPE phase or other route applies to each entry. Steps, exclusions and status, checked December 2026.",
                      body, URL)

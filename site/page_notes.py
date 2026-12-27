"""Written sections for two calculators, two HTS headings and three company pages. Figures come from the sources named under each text."""
from tool_notes import MARGIN, src

CHECKED = "2026-12-27"

FL301 = ("https://public-inspection.federalregister.gov/2026-15181.pdf", "USTR notice, Section 301 action, July 2026")
HTS99 = ("https://hts.usitc.gov/", "USITC, HTS chapter 99")
LIST4A = ("https://www.govinfo.gov/content/pkg/FR-2019-08-20/pdf/2019-17865.pdf", "Federal Register, China Section 301 list, August 20, 2019")

IMPORT_DUTY = MARGIN + """<h2>The same T-shirts, three different bills</h2>
<p>Suppose you buy cotton T-shirts (6109.10.00) for $10,000. The general rate is 16.5%. What you pay at the border still depends on where they were made and how they travel:</p>
<div class="tablewrap"><table><thead><tr><th>Made in</th><th class="num">Duty</th><th class="num">Section 301</th><th class="num">MPF</th><th class="num">HMF</th><th class="num">Total</th></tr></thead><tbody>
<tr><td>Vietnam, by sea</td><td class="num">$1,650.00</td><td class="num">$1,250.00</td><td class="num">$34.64</td><td class="num">$12.50</td><td class="num">$2,947.14</td></tr>
<tr><td>Portugal, by sea</td><td class="num">$1,650.00</td><td class="num">$0</td><td class="num">$34.64</td><td class="num">$12.50</td><td class="num">$1,697.14</td></tr>
<tr><td>Mexico, by truck, USMCA origin proved</td><td class="num">$0</td><td class="num">$0</td><td class="num">$0</td><td class="num">$0</td><td class="num">$0</td></tr></tbody></table></div>
<p>The calculator above gives you the duty, MPF and HMF columns. The Section 301 column is the one people forget. Since July 24, 2026 goods from 60 economies carry an extra 10% or 12.5%. Vietnam is in the 12.5% group. The European Union has a ceiling instead: if the general rate is already 10% or more, nothing is added. Goods from China can carry older Section 301 duties too.</p>
<h2>Why a small shipment pays a bigger fee</h2>
<p>The merchandise processing fee looks like 0.3464%, but its minimum decides the fee on most small entries. Every formal entry worth less than about $9,980 pays the same $34.58. On a $2,600 entry that is 1.3%, almost four times the printed rate. At the other end the fee stops growing at about $193,700.</p>
<p>So two entries of $5,000 pay $69.16, and one entry of $10,000 pays $34.64. If your supplier ships weekly, ask your broker what one combined entry would save, on the fee and on the broker’s own charge per entry.</p>
<h2>Check the value before you check the rate</h2>
<p>Most mistakes in a duty estimate sit in the value box. Start from the price you pay the seller, then correct it:</p>
<ul><li><b>Take out</b> international freight and insurance to the U.S. port, if your price includes them.</li>
<li><b>Add</b> packing you paid for, a selling commission, and royalties you must pay as a condition of the sale.</li>
<li><b>Add</b> the value of anything you gave the factory free or cheaply to make the goods, such as molds, fabric or labels. Customs calls these assists.</li></ul>
<p>With a $10,000 price that includes $1,200 of ocean freight, the customs value is $8,800. For our T-shirts from Vietnam that takes $348 off the duty and the Section 301 line together.</p>
""" + src(("https://public-inspection.federalregister.gov/2026-15530.pdf", "CBP, fees for fiscal year 2027"),
          ("https://www.law.cornell.edu/cfr/text/19/24.23", "19 CFR 24.23, merchandise processing fee"),
          ("https://www.law.cornell.edu/cfr/text/19/24.24", "19 CFR 24.24, harbor maintenance fee"),
          ("https://www.law.cornell.edu/uscode/text/19/1401a", "19 U.S.C. 1401a, customs value"), FL301, HTS99,
          checked=CHECKED, note=" The examples leave out antidumping duties and broker charges.")

FREIGHT_CLASS = MARGIN + """<h2>How far is your pallet from the next class?</h2>
<p>Class moves in steps, so a few pounds or a couple of inches can matter a lot, or not at all. Here are the steps for one common size, a pallet that measures 48 × 40 × 48 inches with the load (53.3 cubic feet):</p>
<div class="tablewrap"><table><thead><tr><th class="num">Gross weight from</th><th class="num">Class</th></tr></thead><tbody>
<tr><td class="num">427 lb</td><td class="num">100</td></tr>
<tr><td class="num">534 lb</td><td class="num">92.5</td></tr>
<tr><td class="num">640 lb</td><td class="num">85</td></tr>
<tr><td class="num">800 lb</td><td class="num">70</td></tr>
<tr><td class="num">1,200 lb</td><td class="num">65</td></tr>
<tr><td class="num">1,600 lb</td><td class="num">60</td></tr></tbody></table></div>
<p>Say yours weighs 780 lb. At 14.6 pounds per cubic foot it is class 85, only 20 lb short of class 70. You do not need to add weight. Take two inches off the height, and the same 780 lb comes to 15.3 pounds per cubic foot: class 70. A flatter top layer or a thinner pallet can do it.</p>
<p>It works in the other direction too. If you sit just above a line, one bulging carton can push you under it when the carrier measures the pallet again. Leave yourself a small margin.</p>
<h2>Two products on one pallet</h2>
<p>Density does not settle a mixed pallet. Under the current rule, the whole pallet is charged at the class of its highest-classed article. Put 100 lb of class 250 goods on a pallet with 500 lb of class 70 goods, and all 600 lb can bill at class 250.</p>
<p>There is a way around it. List each article and its own weight on the bill of lading, state how many pallets hold them, and put a packing slip on each pallet. Then each article is charged at its own class. A proposal to rate most mixed pallets by density was turned down on December 16, 2026, so this rule stays as it is in January 2027.</p>
<h2>The class you used last year may be gone</h2>
<p>July 2025 was the start, not the end. The classification has changed several times since then:</p>
<ul><li><b>December 6, 2025:</b> more items cancelled and merged.</li>
<li><b>May 23, 2026:</b> medicines, toiletries and personal care products, and office machines, among others.</li>
<li><b>December 12, 2026:</b> more products moved to the density scale, including glassware and building woodwork, with new packaging rules for crates and reels.</li></ul>
<p>If you ship any of these, look up the item again before you reuse an old bill of lading. Your carrier can tell you the current item number and class.</p>
""" + src(("https://help.nmfta.org/hc/en-us/articles/38932132157979-NMFC-Changes-FAQ-Can-you-share-with-us-the-density-and-class-breaks-for-the-new-13-sub-structure", "NMFTA, density and class breaks"),
          ("https://www.odfl.com/us/en/resources/freight-knowledge/odfl-blog/nmfc-class-changes.html", "Old Dominion, timeline of class changes"),
          ("https://www.logisticsplus.com/nmfc-changes-effective-may-23-2026/", "Logistics Plus, May 2026 changes"),
          ("https://www.gain.consulting/post/nmfta-rejects-a-third-rewrite-of-the-mixed-pallet-rule-what-item-640-means-for-your-ltl-bills", "Gain Consulting, the mixed pallet rule"),
          checked=CHECKED)

HEADINGS = {
    "9702": """<h2>Is it an original print or a picture of one?</h2>
<p>A signed, numbered print in a good frame can still be a reproduction to customs. What counts is the plate. Heading 9702 takes prints pulled directly from plates or stones that the artist made entirely by hand, in one color or many. Any mechanical or photomechanical step in making the plate takes the print out of the heading.</p>
<div class="tablewrap"><table><thead><tr><th>What you are importing</th><th>Where it goes</th></tr></thead><tbody>
<tr><td>Etching, woodcut or stone lithograph from the artist’s own hand-made plate</td><td>9702</td></tr>
<tr><td>Offset poster of a painting</td><td><a href="/hts/4911/">4911</a></td></tr>
<tr><td>Digital print on canvas, signed and numbered by the artist</td><td><a href="/hts/4911/">4911</a></td></tr></tbody></table></div>
<p>The last row surprises people. In February 2026 U.S. customs ruled on exactly that: a limited edition on canvas, each copy hand-signed with its edition number. It went to 4911. The signature did not help, because the image was printed digitally. The reverse is also true. A real etching without a number can still be an original, although a missing signature means more questions.</p>
<h2>If everything is free, why does the code matter?</h2>
<p>Both headings are free at the general rate, so the difference shows up elsewhere:</p>
<ul><li><b>The 2026 Section 301 duty.</b> The extra 10% or 12.5% that applies to goods from 60 economies since July 24, 2026 has an exception for informational materials, and the text names artworks, posters and photographs. It has to be claimed on the entry, under 9903.05.92.</li>
<li><b>Prints made in China.</b> An older Section 301 duty of 7.5% is separate. Original prints were on that list when it was published in 2019.</li>
<li><b>Prints made in Russia.</b> The note 9903.90.08 in the table below concerns Russian products only. You can ignore it for any other origin.</li></ul>
<p>Take an etching bought in Paris for $4,000 and sent by air. Duty is zero, the Section 301 exception covers it, and the merchandise processing fee is the $34.58 minimum. The same print made in China would add $300.</p>
<h2>What to ask the gallery for</h2>
<ol><li>An invoice that names the artist and says “original”, not only “print” or “lithograph”.</li>
<li>A signed declaration that the print is original and was printed by hand from hand-made plates. The rules ask for it with the entry unless customs waives it. The artist, seller, shipper or importer can sign.</li>
<li>A separate price for an expensive frame. A frame of ordinary kind and value travels with the print. One that is worth more than the picture deserves is classified by itself.</li>
<li>The date of the print, if it may be over 100 years old. That decides between 9702.10 and 9702.90.</li></ol>
""" + src(("https://www.govinfo.gov/content/pkg/GOVPUB-HS4_100-PURL-LPS74259/pdf/GOVPUB-HS4_100-PURL-LPS74259.pdf", "CBP, guide to works of art, 2006"),
          ("https://learning.usitc.gov/hts-docs/documents/Chapter%2097.pdf", "HTS chapter 97 notes"), ("https://www.law.cornell.edu/cfr/text/19/10.48", "19 CFR 10.48, declaration for prints"),
          ("https://www.landedfees.com/rulings/N358409", "CBP ruling N358409, February 2026"),
          ("https://open-gov.usebase.io/rulings/963605", "CBP ruling HQ 963605"), HTS99, LIST4A, checked=CHECKED),
    "4911": """<h2>A poster has four possible codes. How was it printed?</h2>
<p>For pictures and photographs, this heading does not care what the image shows. It asks how old the print is, how it was made and how thick the paper is. Go through the questions in this order and stop at the first yes:</p>
<ol><li><b>Was it printed more than 20 years ago?</b> 4911.91.10.</li>
<li><b>Is it a sheet meant to become part of a book?</b> 4911.91.15.</li>
<li><b>Is it a lithograph on paper or board?</b> Offset printing counts. Up to 0.51 mm thick it is 4911.91.20, above that 4911.91.30.</li>
<li><b>Anything else,</b> such as digital prints and prints on canvas or acrylic: 4911.91.40.</li></ol>
<p>Importers have argued that offset is not lithography. Customs answered in several rulings between 1999 and 2001 that it is, and in one case had a laboratory check the posters. If you do not know the process, ask the printer. It is one line in an email.</p>
<p>The thickness rule has a trap as well. A lithograph that is permanently mounted is measured together with its mounting, so the same poster can change code once it is glued to board.</p>
<h2>Where the code costs money</h2>
<p>Every line here is free at the general rate, which makes the choice look harmless. For goods made in China it is not. The 2019 list behind the 7.5% Section 301 duty names 4911.91.40, along with trade catalogs (4911.10) and other printed matter (4911.99). We did not find the two lithograph lines in that list. A $5,000 order of digital prints from China would owe $375, so the printing process has a price. Ask your broker to confirm the line against the current list.</p>
<p>The newer Section 301 duty, 10% or 12.5% on goods from 60 economies since July 24, 2026, has an exception for informational materials. It names publications, posters and photographs. It does not name printed forms, tickets or cards, so do not assume that all printed paper is covered. The exception is claimed under 9903.05.92.</p>
<h2>Three things that are often filed here by mistake</h2>
<ul><li><b>Original prints</b> from an artist’s hand-made plate belong in <a href="/hts/9702/">9702</a>.</li>
<li><b>Art books with text</b> and numbered pages belong in <a href="/hts/4901/">4901</a>. Pictures without text stay here.</li>
<li><b>Playing cards</b> are in <a href="/hts/9504/">chapter 95</a>.</li></ul>
<p>Brochures and catalogs that are mainly advertising do belong here, in 4911.10, even when they are bound like a book.</p>
""" + src(("https://learning.usitc.gov/hts-docs/documents/Chapter%2049.pdf", "HTS chapter 49 notes"),
          ("https://open-gov.usebase.io/rulings/962891", "CBP ruling HQ 962891"), ("https://open-gov.usebase.io/rulings/965108", "HQ 965108"),
          ("https://www.landedfees.com/rulings/N321491", "N321491, printed picture from China"),
          ("https://www.landedfees.com/rulings/N358409", "N358409, print on canvas"), HTS99, LIST4A, checked=CHECKED),
}


def heading(h):
    t = HEADINGS.get(h)
    return f'{MARGIN}<div class="prose" style="margin-bottom:24px">{t}</div>' if t else ""


LIABILITY = ("https://www.law.cornell.edu/uscode/text/49/14706", "49 U.S.C. 14706, carrier liability")

COMPANIES = {
    "kln": """<h2>Kerry, KLN, KEX: which one has your shipment?</h2>
<p>If your paperwork says Kerry Logistics, you are looking for KLN. Shareholders approved the new name, KLN Logistics Group Limited, on March 28, 2025, and email and web addresses moved to the new domain from April 1. The share kept its number in Hong Kong, 636. Three names still cause confusion:</p>
<ul><li><b>Kerry Logistics Network</b> is the old name of KLN. It is the same company.</li>
<li><b>Kerry Express in Thailand</b> is a parcel company. It has been called KEX since August 2024 and names SF Express as its major shareholder. Track a Thai parcel there, not at KLN.</li>
<li><b>K-APEX, Apex Maritime and Topocean</b> are names KLN lists for its companies in the United States. If one of them is on your bill of lading from Asia, this is the group behind it.</li></ul>
<h2>An Asian group with a big American lane</h2>
<p>KLN works in 58 countries and territories with more than 18,000 people. Its 2025 revenue was HK$56.3 billion. About 30% came from mainland China and 24% from the Americas, more than from Hong Kong itself (13%).</p>
<p>That lane had a hard year. Profit from forwarding in the Americas fell 37% in 2025, and the company put it down to tariff swings on the trade from Asia to the United States. For a shipper this is useful to know when you ask for a rate: request one with an end date, and ask what happens to it if tariffs change while your goods are at sea.</p>
<h2>Before you pay a KLN invoice</h2>
<p>The company has published warnings about emails that ask customers to pay into a different bank account, a copied website and text messages sent in the name of Kerry. A change of company name gives such messages a good excuse. If a mail says the bank details are new, call the office you already know, on a number you already have.</p>
""" + src(("https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0427/2026042700816.pdf", "KLN annual report 2025"),
          ("https://www.kln.com/media/3nll15k4/kln-2025_annual-results-presentation.pdf", "KLN 2025 results presentation"),
          ("https://www.hkexnews.hk/listedco/listconews/sehk/2025/0424/2025042403133_c.pdf", "KLN name change notice"),
          ("https://kln.com/en/statement", "KLN statements"), ("https://www.kln.com/en/network/north-america/usa", "KLN in the USA"),
          ("https://th.kerryexpress.com/en/news/306216/kerry-express-rebrands-as-kex-unveiling-a-new-era-in-delivery-service-with-enhanced-solutions-global-connections-local-deliveries", "KEX, 2024"), checked=CHECKED),
    "landstar": """<h2>You call Landstar. Who drives your load?</h2>
<p>Landstar owns trailers but no trucks. You deal with an independent agent, one of about 960, who runs a business of their own under the Landstar name. The agent then gives your load to one of two kinds of driver:</p>
<div class="tablewrap"><table><thead><tr><th></th><th>Leased owner-operator</th><th>Outside carrier</th></tr></thead><tbody>
<tr><td>Whose authority</td><td>Landstar’s</td><td>The carrier’s own</td></tr>
<tr><td>How many</td><td>8,709 trucks</td><td>67,915 approved carriers, 39,460 of them active</td></tr>
<tr><td>Share of revenue, third quarter of 2026</td><td>39%</td><td>54%</td></tr></tbody></table></div>
<p>So more than half of the revenue is moved by carriers you did not choose. That is normal in this business. But ask the agent before pickup which of the two it will be, and check that the name on the truck matches the answer.</p>
<h2>Declare the value before the truck is loaded</h2>
<p>Landstar’s published truck tariff limits its liability to $2.50 per pound, and to $100,000 per truckload, unless you declare a higher value. Used goods get $1.00 per pound. Here is what that does to a pallet of electronics that weighs 600 lb and is worth $20,000: the limit is $1,500.</p>
<p>To raise it you need two things. Tell the carrier in writing before loading, and write the value on the bill of lading. One without the other is not enough. The tariff also gives you nine months from delivery to file a claim in writing. We read the version from March 2020, so ask your agent for the current one. When an outside carrier hauls the load, ask whose terms apply.</p>
<h2>One name, several registrations</h2>
<p>Landstar System is the parent company. The federal numbers belong to its subsidiaries, and a real document will show one of them. These are the USDOT numbers Landstar publishes for its main motor carriers:</p>
<ul><li>Landstar Ranger: 241572</li><li>Landstar Inway: 216939</li><li>Landstar Ligon: 105213</li><li>Landstar Gemini: 297386</li><li>Landstar Express America: 438639</li></ul>
<p>If someone offers you a load or a truck in Landstar’s name, compare the number with this list, then call the company on the number from its own website. See <a href="/guides/check-carrier-before-booking/">how to check a carrier before booking</a>.</p>
""" + src(("https://www.sec.gov/Archives/edgar/data/853816/000119312526064756/d66072d10k.htm", "Landstar annual report 2025 (10-K)"),
          ("https://www.sec.gov/Archives/edgar/data/0000853816/000119312526434270/d176512dex991.htm", "Landstar third quarter 2026 results"),
          ("https://www.landstar.com/media/vduhe3j1/land-100-a-march-17-2020.pdf", "Landstar rules tariff LAND 100-A"),
          ("https://www.landstar.com/corporate-information/certifications-and-operating-information/", "Landstar operating information"), checked=CHECKED),
    "echo": """<h2>Echo books the truck. Somebody else owns it.</h2>
<p>For most freight Echo is a broker: it takes your order, finds a carrier and manages the shipment. It says it serves about 28,000 clients a year this way. The point to remember comes when something breaks. A broker does not take responsibility for the cargo, so a damage claim goes to the motor carrier. Echo can help you file it, but it does not owe you the money.</p>
<p>That gives you a short list for every load:</p>
<ol><li>Get the name and USDOT number of the carrier, not only Echo’s order number.</li>
<li>Ask how much cargo insurance that carrier has, and compare it with the value of your goods.</li>
<li>Write any damage on the delivery receipt before the driver leaves. By law a carrier must allow at least nine months for a claim, but the proof is made on the dock.</li></ol>
<h2>It is no longer only a broker</h2>
<p>Two purchases changed the company. Roadtex, based in New Jersey, brought temperature-controlled LTL and warehouses. ITS Logistics of Reno, Nevada, joined on March 25, 2026, with drop trailers, container drayage, order fulfillment and its own dedicated fleet. Together Echo and ITS had about $5.2 billion of revenue in 2025.</p>
<p>So the question “are you the broker or the carrier on this load?” now has more than one answer. Ask it each time, and read whose name stands on the bill of lading.</p>
<h2>Can you see what Echo paid the carrier?</h2>
<p>A federal rule says yes. A broker has to keep a record of each transaction for three years, including the carrier, the freight charges and its own compensation, and each party to the transaction may review it. In practice many broker contracts make the other side give up that right. A proposal published in December 2026 would have brokers answer such requests within five business days, but it does not ban these clauses. Look for one before you sign, and decide whether you mind.</p>
""" + src(("https://www.echo.com/company/about-us/", "Echo, about us"),
          ("https://www.prnewswire.com/news-releases/echo-global-logistics-completes-acquisition-of-its-logistics-expanding-integrated-full-supply-chain-solutions-302724368.html", "Echo, ITS Logistics closing, March 2026"),
          ("https://www.freightwaves.com/news/echo-global-logistics-acquires-its-logistics-to-create-5-4-billion-combined-entity", "FreightWaves on ITS"),
          ("https://www.freightwaves.com/news/echo-adds-expedited-ltl-temperature-controlled-warehouses-in-latest-deal", "FreightWaves on Roadtex"),
          ("https://www.fmcsa.dot.gov/faq/does-broker-process-loss-and-damage-claims", "FMCSA, brokers and claims"),
          ("https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-371/subpart-A/section-371.3", "49 CFR 371.3"), ("https://public-inspection.federalregister.gov/2026-25048.pdf", "FMCSA proposal, December 2026"), LIABILITY, checked=CHECKED),
}


def company(slug):
    t = COMPANIES.get(slug)
    return f'{MARGIN}<div class="prose" style="margin-top:28px">{t}</div>' if t else ""

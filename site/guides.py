"""Long-form guides: /guides/ and /guides/<slug>/."""
from html import escape as e

REVIEWED = "2026-12-07"

GUIDES = [
    {
        "slug": "freight-class-density-scale",
        "title": "Freight class in 2026: how the 13-tier density scale works",
        "short": "Freight class explained",
        "desc": "How LTL freight class is set by density since July 19, 2025, how to measure a shipment, and the classic mistakes that cause reclasses.",
        "tool": ("/freight-class-calculator/", "Freight class calculator"),
        "body": """
<p>Freight class decides what you pay for less-than-truckload (LTL) freight. Since <b>July 19, 2025</b>, the National Motor Freight Classification (NMFC) uses a single 13-tier density scale for density-rated items, and many items that used to have a fixed class are now rated by density. If your quotes still use a class from an old bill of lading, they may be wrong in either direction.</p>
<h2>The scale</h2>
<p>Density is pounds per cubic foot. The lower the density, the higher the class and the higher the rate per hundredweight.</p>
<div class="tablewrap"><table><thead><tr><th>Density (lb/ft³)</th><th>Class</th></tr></thead><tbody>
<tr><td>Less than 1</td><td>400</td></tr><tr><td>1 to less than 2</td><td>300</td></tr><tr><td>2 to less than 4</td><td>250</td></tr>
<tr><td>4 to less than 6</td><td>175</td></tr><tr><td>6 to less than 8</td><td>125</td></tr><tr><td>8 to less than 10</td><td>100</td></tr>
<tr><td>10 to less than 12</td><td>92.5</td></tr><tr><td>12 to less than 15</td><td>85</td></tr><tr><td>15 to less than 22.5</td><td>70</td></tr>
<tr><td>22.5 to less than 30</td><td>65</td></tr><tr><td>30 to less than 35</td><td>60</td></tr><tr><td>35 to less than 50</td><td>55</td></tr>
<tr><td>50 or more</td><td>50</td></tr></tbody></table></div>
<p>Classes 55 and 50 at the dense end are what changed most for heavy freight: shipments that used to stop at class 60 can now rate lower.</p>
<h2>How to measure a shipment</h2>
<ol><li>Measure the <b>whole handling unit</b>: the pallet or skid included, at the longest and widest points, including any overhang.</li>
<li>Measure height from the floor to the highest point. If the load cannot be stacked, carriers may treat the space above it as used.</li>
<li>Multiply length × width × height in inches and divide by 1,728 to get cubic feet.</li>
<li>Divide the total weight in pounds, pallet included, by the cubic feet.</li></ol>
<p>Example: a pallet 48 × 40 × 50 inches weighing 600 lb is 55.6 ft³, so its density is 10.8 lb/ft³ and it rates class 92.5.</p>
<h2>Why shipments get reclassed</h2>
<ul><li><b>Measuring the boxes, not the pallet.</b> The carrier measures the handling unit as it arrives on the dock.</li>
<li><b>Rounding down.</b> Carriers usually round each dimension up to the next inch.</li>
<li><b>Using an old item class.</b> If the commodity moved to density rating in 2025, a fixed class on your paperwork is out of date.</li>
<li><b>Ignoring overhang and odd shapes.</b> A crate on a smaller pallet is measured at the crate’s size.</li></ul>
<h2>What density does not decide</h2>
<p>Some commodities still have a class set by their NMFC item regardless of density, for example because of how easily they are damaged or how they must be handled. The item number and its class are in the NMFC, which is licensed by the National Motor Freight Traffic Association. Your carrier or a freight broker can confirm the item for your product.</p>
""",
        "sources": [("National Motor Freight Traffic Association (NMFTA)", "https://nmfta.org/")],
    },
    {
        "slug": "dimensional-weight-2026",
        "title": "Dimensional weight in 2026: UPS, FedEx and USPS all divide by 139",
        "short": "Dimensional weight explained",
        "desc": "What dimensional (DIM) weight is, the 2026 divisors for UPS, FedEx, USPS and international air, and how to cut billable weight.",
        "tool": ("/dim-weight-calculator/", "Dimensional weight calculator"),
        "body": """
<p>Parcel carriers charge for the space a package takes, not just its weight. They work out a dimensional (DIM) weight from the box size and bill whichever is greater: DIM weight or actual weight. That number is the billable weight.</p>
<h2>The formula</h2>
<p>Length × width × height in inches, divided by a divisor, gives DIM weight in pounds. Carriers round each dimension and the result up to the next whole number.</p>
<div class="tablewrap"><table><thead><tr><th>Service</th><th>Divisor</th></tr></thead><tbody>
<tr><td>UPS daily rates, FedEx</td><td>139 in³/lb</td></tr><tr><td>UPS retail rates</td><td>166 in³/lb</td></tr>
<tr><td>USPS, packages over 1 cubic foot (since July 12, 2026)</td><td>139 in³/lb</td></tr>
<tr><td>International express</td><td>5,000 cm³/kg</td></tr><tr><td>Air cargo (IATA)</td><td>6,000 cm³/kg</td></tr></tbody></table></div>
<h2>The USPS change</h2>
<p>On July 12, 2026 USPS lowered its divisor from 166 to 139 for Priority Mail Express, Priority Mail, Ground Advantage and Parcel Select packages larger than one cubic foot (1,728 cubic inches), and started rounding fractional inches up. The same box now bills about 19% heavier at USPS than before, and the three big carriers price space the same way.</p>
<h2>Example</h2>
<p>A 20 × 16 × 12 inch box weighing 9 lb is 3,840 in³. Divided by 139 that is 27.6, rounded up to <b>28 lb</b> billable, three times its real weight.</p>
<h2>How to lower billable weight</h2>
<ul><li>Use the smallest box that protects the product; every inch on each side counts three ways.</li>
<li>Measure the packed box, bulges included, and round up yourself so invoices hold no surprises.</li>
<li>For light, bulky items, compare a poly mailer or a custom box against a stock carton.</li>
<li>For international air, remember the metric divisors: express services usually use 5,000 and air cargo 6,000.</li></ul>
""",
        "sources": [("USPS Notice 123 price list", "https://pe.usps.com/text/dmm300/Notice123.htm")],
    },
    {
        "slug": "ifta-quarterly-return",
        "title": "IFTA explained: who files, how the tax is worked out and when it is due",
        "short": "IFTA filing explained",
        "desc": "A plain-English guide to the International Fuel Tax Agreement: qualified vehicles, fleet MPG, taxable gallons, credits, surcharges, due dates and records.",
        "tool": ("/ifta-calculator/", "IFTA fuel tax calculator"),
        "body": """
<p>The International Fuel Tax Agreement (IFTA) lets interstate carriers report fuel tax once a quarter to their home state or province instead of to every jurisdiction they drive through. The 48 contiguous U.S. states and 10 Canadian provinces take part.</p>
<h2>Who needs an IFTA license</h2>
<p>A qualified motor vehicle travels in two or more member jurisdictions and</p>
<ul><li>has two axles and a gross vehicle weight or registered weight over 26,000 lb (11,797 kg), or</li>
<li>has three or more axles, whatever the weight, or</li>
<li>is used in a combination whose weight is over 26,000 lb.</li></ul>
<p>You get the license and two decals per vehicle from your base jurisdiction, usually where your vehicles are registered and your records are kept.</p>
<h2>How the tax is worked out</h2>
<ol><li><b>Fleet miles per gallon.</b> Total miles of all qualified vehicles in the quarter, in every jurisdiction including non-IFTA ones, divided by total fuel used.</li>
<li><b>Taxable gallons per jurisdiction.</b> Taxable miles in that jurisdiction divided by fleet MPG.</li>
<li><b>Tax due.</b> Taxable gallons × the jurisdiction’s rate for that quarter. Kentucky and Virginia also charge a surcharge on the same gallons.</li>
<li><b>Credit.</b> Gallons you bought there with tax paid at the pump × the same rate. Surcharges get no credit.</li>
<li><b>Net.</b> The total of all jurisdictions is what you pay, or the credit you carry forward or claim back.</li></ol>
<p>Your base jurisdiction collects the net amount and settles with the others. Rates change every quarter, and several states had fuel tax holidays in late 2026, which means two rates in one quarter for those states.</p>
<h2>Due dates</h2>
<div class="tablewrap"><table><thead><tr><th>Quarter</th><th>Return due</th></tr></thead><tbody>
<tr><td>January–March</td><td>April 30</td></tr><tr><td>April–June</td><td>July 31</td></tr><tr><td>July–September</td><td>October 31</td></tr><tr><td>October–December</td><td>January 31</td></tr></tbody></table></div>
<p>A return is due even for a quarter with no travel. When the date falls on a weekend or holiday, the next business day applies.</p>
<h2>Records to keep</h2>
<p>Keep trip records (dates, routes, odometer or GPS distance by jurisdiction) and fuel receipts for every qualified vehicle for four years. Audits ask for distance by jurisdiction that can be traced back to the source records, not just totals.</p>
""",
        "sources": [("IFTA, Inc. (governing body)", "https://www.iftach.org/"), ("New York State IFTA rate sheets", "https://www.tax.ny.gov/forms/highway_use_fuel_use_tax.htm")],
    },
    {
        "slug": "find-hts-code-import-duty",
        "title": "How to find your HTS code and estimate U.S. import duty",
        "short": "HTS codes and import duty",
        "desc": "How U.S. tariff classification works, how to read an HTS line, and how duty, MPF and HMF add up on an entry.",
        "tool": ("/hts-code-lookup/", "HTS code lookup"),
        "body": """
<p>Every product imported into the United States is classified under a 10-digit code in the Harmonized Tariff Schedule of the United States (HTS). The code sets the duty rate, the statistics the shipment counts toward, and which other agency rules apply. Getting it right is the importer’s legal responsibility, even when a broker files the entry.</p>
<h2>Reading the code</h2>
<ul><li><b>Digits 1–2: chapter</b>, for example 87 for vehicles.</li><li><b>Digits 1–4: heading</b>, for example 8712 for bicycles.</li>
<li><b>Digits 1–6: subheading</b>, the international Harmonized System code shared by more than 200 countries.</li>
<li><b>Digits 7–8:</b> the U.S. rate line.</li><li><b>Digits 9–10:</b> the statistical suffix you declare.</li></ul>
<h2>How to classify a product</h2>
<ol><li>Describe the product precisely: what it is, what it is made of and what it is used for.</li>
<li>Find the heading whose wording covers it. Section and chapter notes can include or exclude products, so read them.</li>
<li>Work down the indented lines. “Other” catches whatever the lines above it do not.</li>
<li>Look for a CBP ruling on a similar product in the CROSS database. For certainty before you import, you can ask CBP for a binding ruling.</li></ol>
<h2>Reading the rate columns</h2>
<ul><li><b>General:</b> the normal trade relations rate for most countries. It can be a percentage of value, an amount per unit (for example 4.4¢/kg), or both.</li>
<li><b>Special:</b> lower rates under free trade agreements and preference programs, shown with program codes in brackets.</li>
<li><b>Column 2:</b> the rate for the few countries without normal trade relations.</li></ul>
<h2>What an entry costs</h2>
<ul><li><b>Duty:</b> the rate applied to the customs value, which is usually the price paid for the goods, not including international freight and insurance.</li>
<li><b>Merchandise processing fee:</b> 0.3464% of value on formal entries (over $2,500), at least $34.58 and at most $670.86 from October 1, 2026.</li>
<li><b>Harbor maintenance fee:</b> 0.125% of value for goods arriving by ship.</li>
<li><b>Additional duties:</b> Chapter 99 of the HTS holds extra duties, such as Section 232 and Section 301 tariffs, that apply on top for certain products and countries. A note like “See 9903.88.15” on a line points to one. Antidumping and countervailing duties are separate again.</li></ul>
""",
        "sources": [("USITC Harmonized Tariff Schedule", "https://hts.usitc.gov/"), ("CBP CROSS rulings database", "https://rulings.cbp.gov/"), ("CBP: merchandise processing fees (FY2027 notice)", "https://www.federalregister.gov/d/2026-15530")],
    },
    {
        "slug": "check-carrier-before-booking",
        "title": "How to check a trucking company before you book a load",
        "short": "Vetting a carrier",
        "desc": "The checks shippers and brokers run on a carrier’s USDOT number, MC authority, insurance and identity to avoid fraud and double brokering.",
        "tool": ("/dot-number-lookup/", "DOT and MC number lookup"),
        "body": """
<p>Cargo theft and double brokering often start with a carrier that is not who it claims to be. A few public records, checked in the right order, catch most problems before a truck is dispatched.</p>
<h2>1. Confirm the USDOT number and the name</h2>
<p>Every interstate motor carrier has a USDOT number. Look it up and check that the legal name, the city and the fleet size match what the carrier told you. A company with two trucks offering coast-to-coast capacity on short notice deserves a second look.</p>
<h2>2. Check operating authority</h2>
<p>For-hire carriers moving regulated freight across state lines need active operating authority, shown as an MC number; brokers need broker authority and freight forwarders FF authority. Check that the authority is <b>active</b> today in FMCSA’s Licensing and Insurance system, and how long it has been active. Very new authority is not a red flag on its own, but it is a reason to check everything else carefully.</p>
<h2>3. Verify insurance directly</h2>
<p>A certificate of insurance can be forged. Compare it with the insurance on file at FMCSA, and call the insurer or agent listed, using a number you looked up yourself, to confirm the policy is in force and covers the equipment and commodity. Brokers must also keep a $75,000 surety bond or trust fund (BMC-84 or BMC-85) on file.</p>
<h2>4. Look at safety and paperwork</h2>
<ul><li><b>Safety rating:</b> most carriers are not rated; an “Unsatisfactory” rating means the carrier may not operate.</li>
<li><b>MCS-150 date:</b> carriers must update their registration every two years. An old date suggests records may be stale.</li>
<li><b>Out-of-service rates</b> and crash history on FMCSA’s SAFER snapshot.</li></ul>
<h2>5. Watch for identity theft</h2>
<ul><li>The email domain or phone number does not match the one on the carrier’s FMCSA record or website.</li>
<li>Last-minute requests to change payment details or to send the load to a different carrier.</li>
<li>A rate well below the market, or pressure to skip your normal checks.</li></ul>
<p>When something does not match, call the carrier back on the phone number listed on its FMCSA registration, not the one in the email.</p>
""",
        "sources": [("FMCSA SAFER company snapshot", "https://safer.fmcsa.dot.gov/CompanySnapshot.aspx"), ("FMCSA Licensing and Insurance", "https://li-public.fmcsa.dot.gov/")],
    },
    {
        "slug": "fuel-surcharge-formula",
        "title": "Fuel surcharge per mile: the formula and how to set it up",
        "short": "Fuel surcharge formula",
        "desc": "How a per-mile fuel surcharge is calculated from the weekly EIA diesel price, how to choose the base price and MPG, and common contract terms.",
        "tool": ("/fuel-surcharge-calculator/", "Fuel surcharge calculator"),
        "body": """
<p>A fuel surcharge moves the cost of diesel above an agreed base price from the carrier to the shipper, so linehaul rates do not have to be renegotiated every time fuel moves. Most U.S. truckload contracts use the same simple formula.</p>
<h2>The formula</h2>
<p><b>Surcharge per mile = (current diesel price − base price) ÷ miles per gallon</b></p>
<p>Example: diesel at $3.90, a base of $1.25 and 6.5 mpg give (3.90 − 1.25) ÷ 6.5 = <b>$0.408 per mile</b>. On a 1,000-mile load that is $407.69.</p>
<h2>Which diesel price</h2>
<p>Contracts usually use the U.S. Energy Information Administration’s weekly retail on-highway diesel price, dated each Monday and released on Tuesday, either the national average or a regional one such as the Gulf Coast or California. The contract should say which series and which week applies to a load, typically the price published on or before the pickup date.</p>
<h2>Choosing the base and MPG</h2>
<ul><li><b>Base price:</b> the fuel price already built into the linehaul rate. $1.25 is a long-standing convention; a higher base means a lower surcharge.</li>
<li><b>MPG:</b> 6 to 6.5 is common for dry van truckload. A lower MPG raises the surcharge.</li>
<li><b>Steps:</b> some schedules use tables in steps of 5 or 10 cents rather than the exact formula. The result is close but not identical.</li></ul>
<h2>Percentage surcharges</h2>
<p>LTL carriers and parcel companies usually apply a percentage of the linehaul or base charge instead, from a table that rises with the diesel price. Those tables are set by each carrier and change often, so check the carrier’s current table rather than converting from a per-mile figure.</p>
""",
        "sources": [("EIA weekly retail on-highway diesel prices", "https://www.eia.gov/petroleum/gasdiesel/")],
    },
    {
        "slug": "cbm-container-loading",
        "title": "CBM, revenue tons and how much fits in a container",
        "short": "CBM and container loading",
        "desc": "How to calculate cubic meters, how LCL ocean freight and air freight are charged, and realistic loading figures for 20ft, 40ft and high cube containers.",
        "tool": ("/cbm-calculator/", "CBM and container calculator"),
        "body": """
<p>Ocean and air freight are priced on space as well as weight. Knowing the cubic meters (CBM) of a shipment tells you how it will be charged and whether a full container is cheaper than sharing one.</p>
<h2>Calculating CBM</h2>
<p>Length × width × height in meters gives the volume of one carton; multiply by the number of cartons. In centimeters, divide the result by 1,000,000. A carton 60 × 40 × 40 cm is 0.096 m³, so 100 cartons are 9.6 CBM.</p>
<h2>How LCL is charged</h2>
<p>Less-than-container-load (LCL) ocean freight is charged per <b>revenue ton</b> (also called W/M): the greater of the volume in cubic meters and the weight in metric tons, comparing 1 m³ with 1,000 kg. 9.6 CBM weighing 2,400 kg is charged as 9.6 revenue tons; 3 CBM weighing 4,500 kg as 4.5. The <a href="/revenue-ton-calculator/">revenue ton calculator</a> does the comparison and prices it at your rate.</p>
<h2>How air is charged</h2>
<p>Air cargo uses a chargeable weight: the greater of the actual weight and the volume in cubic centimeters divided by 6,000. Express services usually divide by 5,000. The same 9.6 CBM is 1,600 kg chargeable as air cargo.</p>
<h2>Container sizes</h2>
<div class="tablewrap"><table><thead><tr><th>Container</th><th>Inside (L × W × H, m)</th><th>Volume</th></tr></thead><tbody>
<tr><td>20' standard</td><td>5.90 × 2.35 × 2.39</td><td>about 33 m³</td></tr><tr><td>40' standard</td><td>12.03 × 2.35 × 2.39</td><td>about 67.5 m³</td></tr>
<tr><td>40' high cube</td><td>12.03 × 2.35 × 2.69</td><td>about 76 m³</td></tr><tr><td>45' high cube</td><td>13.56 × 2.35 × 2.69</td><td>about 85.7 m³</td></tr></tbody></table></div>
<p>Inside dimensions vary a little by manufacturer. Cartons never fill every corner, so plan on loading noticeably less than the full volume, especially with mixed carton sizes or palletized cargo, and check the maximum payload, which limits heavy cargo long before the box is full.</p>
<h2>LCL or FCL?</h2>
<p>As a rough rule, once a shipment reaches about half the volume of a 20' container, compare a full container (FCL) quote with LCL: the full box can cost less and avoids handling at consolidation warehouses.</p>
""",
        "sources": [("IATA cargo (volumetric weight standard)", "https://www.iata.org/en/programs/cargo/")],
    },
    {
        "slug": "forwarder-broker-carrier",
        "title": "Freight forwarder, broker, carrier, NVOCC: who does what",
        "short": "Forwarder vs broker vs carrier",
        "desc": "The difference between carriers, freight brokers, freight forwarders, NVOCCs and customs brokers, and which licenses each needs in the United States.",
        "tool": ("/freight-forwarders/", "Freight forwarder directory"),
        "body": """
<p>Shipping a load can involve several companies, and the names are often used loosely. The legal role matters: it decides who is liable for the cargo and which license the company needs.</p>
<h2>Carrier</h2>
<p>The company that physically moves the freight: a trucking company, railroad, airline or shipping line. In the United States, an interstate for-hire motor carrier needs a USDOT number and operating authority (an MC number) from FMCSA, plus insurance on file.</p>
<h2>Freight broker</h2>
<p>A broker arranges transportation by a carrier for a shipper but does not move the freight or take legal responsibility for it as a carrier. U.S. property brokers need FMCSA broker authority and a $75,000 bond or trust fund.</p>
<h2>Freight forwarder</h2>
<p>A forwarder takes responsibility for the shipment from origin to destination, often consolidating shipments and using other carriers for the actual moves. For U.S. domestic surface freight, forwarders register with FMCSA (FF numbers). International forwarders also handle documents, customs and insurance across several modes.</p>
<h2>NVOCC and ocean forwarder</h2>
<p>For ocean freight to or from the United States, intermediaries are licensed by the Federal Maritime Commission as ocean transportation intermediaries. A non-vessel-operating common carrier (NVOCC) issues its own bills of lading and buys space from shipping lines; an ocean freight forwarder books and handles shipments on behalf of shippers.</p>
<h2>Customs broker</h2>
<p>A licensed customs broker files import entries and pays duties on the importer’s behalf. In the United States, customs brokers are licensed by CBP. Many forwarders have a customs brokerage arm, but the license belongs to the broker, and the importer remains responsible for what is declared.</p>
<h2>Choosing one</h2>
<ul><li>Ask which role the company plays on your shipment and whose bill of lading or contract you will receive.</li>
<li>Check its license or registration with the agency that issues it.</li>
<li>Ask what cargo liability it accepts and how much; it is often limited by law or contract to far less than the cargo’s value.</li></ul>
""",
        "sources": [("FMCSA registration", "https://www.fmcsa.dot.gov/registration"), ("Federal Maritime Commission: OTI licensing", "https://www.fmc.gov/"), ("CBP: customs brokers", "https://www.cbp.gov/trade/programs-administration/customs-brokers")],
    },
    {
        "slug": "how-to-import-into-the-us",
        "title": "How to import goods into the United States: a step-by-step guide",
        "short": "Importing into the U.S.",
        "desc": "The steps of a commercial import into the U.S. in order: classification, duty, other agency rules, the customs bond, ISF, entry and release, with the 2026 changes to low-value shipments.",
        "tool": ("/import-requirements/", "Check import requirements by HTS code"),
        "sources": [("CBP: Importing into the United States", "https://www.cbp.gov/trade/basic-import-export/importer-exporter-tips"),
                    ("CBP: Importer Security Filing (10+2)", "https://www.cbp.gov/border-security/ports-entry/cargo-security/importer-security-filing-102"),
                    ("Federal Register: indefinite suspension of the de minimis exemption (June 24, 2026)", "https://www.federalregister.gov/documents/2026/06/24/2026-12670/indefinite-suspension-of-the-de-minimis-exemption-for-merchandise-arriving-through-all-modes-other"),
                    ("USITC: Harmonized Tariff Schedule", "https://hts.usitc.gov/")],
        "body": """
<p>Every commercial import into the United States follows the same path: you work out what the goods are for customs purposes, what they will cost to bring in, which agencies have a say, and then file the right data at the right time. Getting the early steps right is what keeps a shipment from sitting at the port.</p>
<h2>1. Classify the goods</h2>
<p>Everything starts with the 10-digit code in the Harmonized Tariff Schedule (HTS). The code sets the duty rate, decides which other agencies are involved and drives the statistics CBP collects. The importer is responsible for the classification, even when a broker files the entry. <a href="/guides/find-hts-code-import-duty/">How to find the right HTS code</a>, or search directly with the <a href="/hts-code-lookup/">HTS code lookup</a>.</p>
<h2>2. Estimate the landed cost</h2>
<p>Duty is usually a percentage of the customs value, plus fees such as the merchandise processing fee and, for ocean shipments, the harbor maintenance fee. Additional duties under Section 301 or Section 232 can apply on top for some products and origins. The <a href="/import-duty-calculator/">import duty calculator</a> adds these up for a single line.</p>
<h2>3. Check other agency rules</h2>
<p>Many products need data, permits or certificates from agencies other than CBP: FDA for food, drugs, cosmetics and medical devices; USDA for plants, animals and meat; EPA for chemicals, pesticides and engines; CPSC for consumer products; and others. These are the requirements most likely to hold a shipment. <a href="/import-requirements/">Check your HTS code for agency requirements</a>.</p>
<h2>4. Get set up as an importer</h2>
<ul><li><b>Importer of record number.</b> Usually your IRS employer identification number (EIN), registered with CBP.</li>
<li><b>Customs broker.</b> Not required by law, but most importers use a licensed broker to file entries. The broker needs a power of attorney from you.</li>
<li><b>Customs bond.</b> Required for formal entries. A single-transaction bond covers one entry; a continuous bond covers all entries for a year and is usually cheaper if you import regularly. Ocean importers also need a bond for the Importer Security Filing.</li></ul>
<h2>5. File the Importer Security Filing (ocean only)</h2>
<p>For goods arriving by ocean vessel, the Importer Security Filing, known as “10+2”, must reach CBP no later than 24 hours before the cargo is loaded at the foreign port. Late, inaccurate or missing filings can lead to liquidated damages of $5,000 per violation, so it is usually handled by your forwarder or broker as soon as the booking is made.</p>
<h2>6. Entry, release and entry summary</h2>
<ol><li><b>Entry.</b> Entry documents are filed within 15 calendar days of arrival. CBP and other agencies review them and may hold the goods for examination.</li>
<li><b>Release.</b> Once cleared, the goods are released for delivery.</li>
<li><b>Entry summary.</b> The entry summary (CBP Form 7501 data) and estimated duties are filed within 10 working days of release.</li>
<li><b>Liquidation.</b> CBP finalizes the duty, usually about 314 days after entry. Until then CBP can adjust the amount, and you can claim refunds through a post-summary correction or protest.</li></ol>
<h2>Formal or informal entry</h2>
<p>Shipments valued over $2,500 generally need a formal entry with a bond. Shipments of $2,500 or less can usually use the simpler informal entry, although some goods need a formal entry whatever their value.</p>
<h2>The end of duty-free de minimis</h2>
<p>Until 2025, shipments worth $800 or less could enter duty-free under the de minimis exemption. An executive order suspended it for all countries from August 2025, and CBP has since made the suspension indefinite by rule: from June 24, 2026 for non-postal shipments and from July 24, 2026 for mail. Low-value shipments must now go through formal or informal entry and pay any duty owed, and the exemption is due to be repealed by law from July 1, 2027. Online sellers shipping parcels to U.S. customers should price duty into every order.</p>
<h2>Moving the goods</h2>
<p>Once released, the goods still have to reach you. <a href="/guides/forwarder-broker-carrier/">Forwarders, brokers and carriers explained</a> covers who does what, and our <a href="/freight-forwarders/">directory of forwarders</a> lists the major companies by country.</p>
""",
    },
    {
        "slug": "export-to-turkey-import-duty-igv",
        "title": "Shipping U.S. goods to Türkiye: import duty, additional duty (İGV) and VAT",
        "short": "Exporting to Türkiye",
        "desc": "What a Turkish buyer pays on goods made in the United States: the customs duty for “other countries”, the additional customs duty (İGV) that EU goods avoid, 20% VAT and excise, with worked examples and how to look up any GTİP code.",
        "tool": ("/hts-code-lookup/", "Compare duty in five markets by HTS code"),
        "sources": [("T.C. Ticaret Bakanlığı: İthalat Rejimi Kararı (Karar 3350), consolidated lists", "https://ticaret.gov.tr/ithalat/ithalat-mevzuati/ithalat-rejimi-karari-igv-karari-ve-ithalat-tebligleri"),
                    ("T.C. Ticaret Bakanlığı: İthalatta İlave Gümrük Vergisi Uygulanmasına İlişkin Karar (Karar 3351), consolidated", "https://ticaret.gov.tr/ithalat/ithalat-mevzuati/ithalat-rejimi-karari-igv-karari-ve-ithalat-tebligleri/2-ithalatta-ilave-gumruk-vergisi-uygulanmasina-iliskin-karar-karar-sayisi-3351-karar-metni-ve-tablolar-konsolide-edilmis-olup-gunceldir"),
                    ("Resmî Gazete: 2026 Türk Gümrük Tarife Cetveli (Karar 10781)", "https://www.resmigazete.gov.tr/eskiler/2025/12/20251230M1-2.pdf"),
                    ("Gelir İdaresi Başkanlığı: Katma Değer Vergisi", "https://www.gib.gov.tr/"),
                    ("USITC: Harmonized Tariff Schedule", "https://hts.usitc.gov/")],
        "body": """
<p>Türkiye is in a customs union with the European Union for industrial goods and has free trade agreements with many other countries, but not with the United States. Goods made in the U.S. therefore pay the duty for <b>“other countries”</b> (Diğer Ülkeler) and, for thousands of products, an <b>additional customs duty</b> (ilave gümrük vergisi, İGV) on top. The same goods made in the EU usually pay neither. That gap is the first thing to check before quoting a Turkish buyer.</p>
<h2>1. Find the Turkish code (GTİP)</h2>
<p>Türkiye uses a 12-digit code, the GTİP. The first 6 digits are the international Harmonized System subheading, the same as the first 6 digits of the U.S. HTS code; the remaining 6 digits are Turkish. Start from your HTS code: on each HTS heading page on LoadAndDuty you will find the Turkish duty for the same 6-digit subheading next to the U.S., UK, EU and Canadian rates. The final 12-digit code should be confirmed by the importer’s customs broker (gümrük müşaviri) in Türkiye.</p>
<h2>2. Customs duty</h2>
<p>The applied duty comes from the lists attached to the Import Regime Decree (İthalat Rejimi Kararı). Industrial goods are in list II, agricultural goods in lists I and III, and fish in list IV. Each list has a column per country group; U.S.-origin goods use the last column, “DÜ” (other countries). Many industrial goods are duty-free or low, because Türkiye applies the EU’s common external tariff to them, but clothing, footwear and many foods carry high rates.</p>
<h2>3. Additional customs duty (İGV)</h2>
<p>The İGV decree (Karar 3351) adds a second duty for goods that are not of EU or free-trade-partner origin. It covers more than 4,500 tariff lines, including furniture, textiles, footwear, cosmetics, home appliances and many consumer goods, at rates commonly between 5% and 40%. Goods of EU origin shipped with an A.TR movement certificate, and goods with proven preferential origin from a free-trade partner, do not pay it; U.S. goods do. The tables were last consolidated by the Ministry of Trade after Karar 11508 of 11 July 2026.</p>
<h2>4. VAT and excise</h2>
<ul><li><b>VAT (KDV)</b> is charged at import on the customs value plus all duties. The standard rate is 20%; some goods have reduced rates of 10% or 1%.</li>
<li><b>Special consumption tax (ÖTV)</b> applies to cars and other vehicles, fuel, tobacco, alcohol, mobile phones and some luxury goods, and can be the largest tax on those products.</li></ul>
<p>Türkiye values imports on a <b>CIF basis</b>: the duty is calculated on the price of the goods plus freight and insurance to the Turkish border, not on the FOB price that U.S. Customs uses.</p>
<h2>Worked examples</h2>
<p>Rates for U.S.-origin goods from the December 2026 Turkish data. Amounts are for a shipment with a CIF value of US$10,000, before ÖTV and port charges.</p>
<div class="tablewrap"><table><thead><tr><th>Goods (GTİP)</th><th class="num">Duty</th><th class="num">İGV</th><th class="num">Duty + İGV</th><th class="num">VAT 20%</th><th class="num">Total taxes</th></tr></thead><tbody>
<tr><td>Wooden dining-room furniture (9403.60.10)</td><td class="num">0%</td><td class="num">30%</td><td class="num">$3,000</td><td class="num">$2,600</td><td class="num">$5,600</td></tr>
<tr><td>Men’s cotton T-shirts, knitted (6109.10)</td><td class="num">12%</td><td class="num">39%</td><td class="num">$5,100</td><td class="num">$3,020</td><td class="num">$8,120</td></tr>
<tr><td>Make-up preparations, blush (3304.99)</td><td class="num">0%</td><td class="num">25%</td><td class="num">$2,500</td><td class="num">$2,500</td><td class="num">$5,000</td></tr>
<tr><td>Laptop computers (8471.30)</td><td class="num">0%</td><td class="num">–</td><td class="num">$0</td><td class="num">$2,000</td><td class="num">$2,000</td></tr></tbody></table></div>
<p class="note">VAT is 20% of the CIF value plus duty and İGV. For EU-origin goods with an A.TR certificate, the furniture, T-shirt and blush lines above would pay no duty and no İGV, only VAT. Rates change several times a year; always check the current code.</p>
<h2>5. Other requirements</h2>
<ul><li><b>Broker and importer.</b> Imports are declared through Türkiye’s customs system by a licensed customs broker on behalf of an importer with a Turkish tax number.</li>
<li><b>Origin.</b> A certificate of origin is commonly asked for. Since U.S. goods already pay the “other countries” rates, origin proof matters most where country-specific measures, quotas or anti-dumping duties apply.</li>
<li><b>Product safety and standards.</b> Many consumer and industrial products need conformity checks through the risk-based TAREKS system, CE marking where EU rules apply, and Turkish-language labelling.</li>
<li><b>Anti-dumping.</b> Türkiye applies anti-dumping duties to some products from some countries; your buyer’s broker can check the code against them.</li></ul>
<h2>What this means for pricing</h2>
<p>For products where İGV applies, a U.S. supplier is often competing against EU or Turkish suppliers who pay 25% to 40% less tax at the border. Where both the duty and İGV are zero, as for many machines and electronics, U.S. goods compete on price and lead time alone. Check the HTS heading page for your product before quoting: the five-market table shows the Turkish duty and İGV for each subheading.</p>
""",
    },
    {
        "slug": "canada-counter-tariffs-us-goods",
        "title": "Canada’s counter-tariffs on U.S. goods: what an exporter or importer pays now",
        "short": "Canada counter-tariffs",
        "desc": "The 15%, 25% and 50% surtaxes Canada applies to U.S.-origin goods since September 8, 2026, how they are calculated with GST, which goods are exempt, and the remission that can waive them.",
        "tool": ("/hts-code-lookup/", "Look up the HTS code and Canada’s normal duty"),
        "body": """
<p>Canada charges an extra customs <b>surtax</b> on a list of goods that originate in the United States. It sits on top of the normal duty in the Customs Tariff, and it is the main reason a U.S. product can cost a Canadian buyer much more in 2026 than the same product from Mexico or Europe. This guide covers the rules as published by the Department of Finance and the Canada Border Services Agency (CBSA).</p>
<h2>The orders in force</h2>
<ul><li><b>United States Surtax Order (2026)</b>, in force since 12:01 a.m. on September 8, 2026. Surtax of 15% (Schedule 1), 25% (Schedule 2) or 50% (Schedule 3) of the value for duty, on about C$27.6 billion of U.S. imports. It answers the U.S. decision to apply a 50% tariff to the same value of Canadian goods, and the rates match the U.S. rates. Finance Canada names furniture, clothing and apparel among the 50% goods, and appliances, dairy such as cheese and some steel and aluminum derivative products among the 25% goods.</li>
<li><b>United States Surtax Order (Steel and Aluminum 2025)</b>, in force since March 13, 2025 and restructured on September 8, 2026 into 25% and 50% tiers.</li>
<li><b>United States Surtax Order (Motor Vehicles 2025)</b>, 25% since April 9, 2025, on U.S. vehicles that do not qualify under CUSMA and on the non-Canadian, non-Mexican content of those that do.</li></ul>
<p>The broad 25% surtaxes from March 2025 on goods such as orange juice, wine, appliances and computers were removed on September 1, 2025. If you read about them, they are no longer charged; the 2026 list replaced them with a new one.</p>
<h2>Which goods count as U.S. goods</h2>
<p>The surtax follows country-of-origin marking rules, not where the goods were shipped from. A U.S.-made product shipped from a warehouse in another country still pays it. Goods that can be marked as made in Puerto Rico, Guam, the Northern Mariana Islands, American Samoa or the U.S. Virgin Islands are not covered. CBSA’s notice does not exempt goods that qualify under CUSMA: a duty-free CUSMA good can still owe the surtax.</p>
<p>Low-value shipments are not exempt either. The surtax applies to courier and postal shipments under the de minimis thresholds and to goods brought in by travellers.</p>
<h2>How it is calculated</h2>
<p>The surtax is a percentage of the value for duty, added to any normal duty and anti-dumping duty. GST (5%) is then charged on the value for tax, which includes the surtax, so the surtax is taxed too. Provincial sales tax or HST is extra where it applies.</p>
<div class="tablewrap"><table><thead><tr><th>Example (value for duty C$2,000)</th><th class="num">Duty</th><th class="num">Surtax</th><th class="num">GST 5%</th><th class="num">Total at the border</th></tr></thead><tbody>
<tr><td>U.S.-made wooden table, CUSMA-qualifying, on the 50% list</td><td class="num">C$0</td><td class="num">C$1,000</td><td class="num">C$150</td><td class="num">C$1,150</td></tr>
<tr><td>Same table made in Mexico</td><td class="num">C$0</td><td class="num">–</td><td class="num">C$100</td><td class="num">C$100</td></tr>
<tr><td>U.S. good on the 25% list</td><td class="num">C$0</td><td class="num">C$500</td><td class="num">C$125</td><td class="num">C$625</td></tr></tbody></table></div>
<p>Brokers declare the surtax on the Commercial Accounting Declaration with code 26186A (15%), 26186B (25%) or 26186C (50%).</p>
<h2>Exemptions</h2>
<ul><li>Goods that were already in transit to Canada on September 8, 2026, with proof such as a bill of lading.</li>
<li>Most Chapter 98 and 99 goods, Canadian goods returned after export, goods repaired or altered abroad, non-resident baggage and goods under the Import for Re-Export Program.</li>
<li>Where a good falls under both this order and the steel derivative goods surtax, only one surtax applies.</li></ul>
<h2>Remission: when the surtax is waived or refunded</h2>
<p>The <b>United States Surtax Remission Order (2025)</b> waives the surtax for some imports without an application (“horizontal remission”). Since November 9, 2026 it covers, until June 30, 2028, goods used by certain public health, public safety, national security and public education organizations, and non-steel goods used in manufacturing or processing, agricultural production, food and beverage packaging, and mining, quarrying or oil and gas extraction. Finance Canada is removing this relief for some goods made in Canada: certain trailers from December 1, 2026, and certain aluminum wire and extrusions and paperboard products from February 1, 2027.</p>
<p>Importers outside these categories can ask Finance Canada for case-by-case remission, for example where an input cannot be sourced in Canada or from another country, or under a contract signed before the surtax. The CBSA Duties Relief and Duty Drawback programs can also relieve the surtax on goods that are processed and exported.</p>
<h2>What to check before you ship</h2>
<ol><li>Find the 10-digit Canadian tariff item. The first 6 digits match the U.S. HTS code; our <a href="/hts-code-lookup/">HTS pages</a> show Canada’s normal MFN duty next to the U.S. rate (the surtax is not included there).</li>
<li>Look the item up in Finance Canada’s list of products subject to counter-tariffs from September 8, 2026, and note the schedule.</li>
<li>Check whether the buyer’s use falls under horizontal remission, or whether a remission request is worth making.</li>
<li>If the goods could be sourced from Mexico or another country, compare the landed cost; the surtax applies to U.S. origin only.</li></ol>
<p>These measures change with the trade dispute. Check the date on Finance Canada’s list and CBSA’s notice before you quote a price.</p>
""",
        "sources": [("CBSA Customs Notice 26-23: United States Surtax Order (2026)", "https://www.cbsa-asfc.gc.ca/publications/cn-ad/cn26-23-eng.html"),
                    ("Finance Canada: Countermeasures announced August 25, 2026", "https://www.canada.ca/en/department-finance/news/2026/08/canada-announces-targeted-countermeasures-and-substantive-support-for-workers-and-businesses-in-response-to-us-tariffs.html"),
                    ("Finance Canada: List of U.S. products subject to counter-tariffs from September 8, 2026", "https://www.canada.ca/en/department-finance/news/2026/08/list-of-products-from-the-united-states-subject-to-counter-tariffs-effective-september-8-2026.html"),
                    ("Canada Gazette Part II: United States Surtax Order (2026), SOR/2026-186", "https://gazette.gc.ca/rp-pr/p2/2026/2026-09-23/html/sor-dors186-eng.html"),
                    ("Finance Canada: Tariff relief modified, November 9, 2026", "https://www.canada.ca/en/department-finance/news/2026/11/canada-modifies-tariff-relief-measures-to-better-support-workers-and-businesses.html"),
                    ("Finance Canada: Tariff relief for importers of U.S. goods", "https://www.canada.ca/en/department-finance/programs/international-trade-finance-policy/canadas-tariff-responses/tariff-relief-canadian-importing-goods-us.html"),
                    ("Finance Canada: Response to U.S. tariffs (archived page, removals of September 1, 2025)", "https://www.canada.ca/en/department-finance/programs/international-trade-finance-policy/canadas-response-us-tariffs.html")],
    },
    {
        "slug": "export-us-goods-to-eu-zero-tariff",
        "title": "Exporting U.S. goods to the EU: zero duty on industrial goods since July 1, 2026",
        "short": "U.S. goods into the EU",
        "desc": "Regulation (EU) 2026/1455 removed EU customs duty on U.S.-origin goods in chapters 25 to 97. What is covered, how to prove U.S. origin, what still applies (import VAT, product rules), the steel and aluminum review on December 31, 2026 and the 2029 end date.",
        "tool": ("/hts-code-lookup/", "Find the HTS code and the EU’s normal duty"),
        "body": """
<p>Since July 1, 2026 the European Union charges no customs duty on most goods made in the United States. It is the EU’s side of the EU–U.S. Joint Statement of August 21, 2025, put into law by <b>Regulation (EU) 2026/1455</b>. For a U.S. exporter it removes the duty line from the landed cost of almost every manufactured product; it does not remove import VAT or EU product rules.</p>
<h2>What is covered</h2>
<ul><li><b>Industrial goods at 0%:</b> Annex I to the regulation lists whole chapters 25 to 97 of the EU Combined Nomenclature: minerals, chemicals, plastics, textiles, metals, machinery, electronics, vehicles, aircraft, instruments, furniture and toys. A few lines in chapters 29, 33 and 38 are left out (for example mannitol, sorbitol and some flavoring mixtures), and chapter 35 is limited to glues and enzymes.</li>
<li><b>Some food and farm goods:</b> selected lines are also at 0%; for others the regulation removes the percentage duty but keeps the entry-price duty (certain fruit, vegetables and grape juice), and 20 tariff quotas open limited volumes at reduced or zero duty, for example for nuts, pork and Alaska pollock.</li>
<li><b>Lobster</b> is covered by a separate regulation, (EU) 2026/1461.</li></ul>
<p>The preference only applies to goods of U.S. origin. In the EU’s TARIC database each code still shows the general third-country duty, with a separate “tariff preference” line at 0% for the United States under Regulation 2026/1455.</p>
<h2>What it changes on a shipment</h2>
<div class="tablewrap"><table><thead><tr><th>U.S.-origin product (CN code)</th><th class="num">Duty before July 2026</th><th class="num">Duty now</th><th class="num">Saving on €10,000</th></tr></thead><tbody>
<tr><td>Centrifugal pump, other (8413 70 59 90)</td><td class="num">1.7%</td><td class="num">0%</td><td class="num">€170</td></tr>
<tr><td>Lamp or light fitting (9405 11 90 90)</td><td class="num">2.7%</td><td class="num">0%</td><td class="num">€270</td></tr>
<tr><td>Other plastic articles (3926 90 97 90)</td><td class="num">6.5%</td><td class="num">0%</td><td class="num">€650</td></tr>
<tr><td>New petrol passenger car, 1,500–3,000 cc (8703 23 19 90)</td><td class="num">10%</td><td class="num">0%</td><td class="num">€1,000</td></tr></tbody></table></div>
<p>The “before” rates are the EU’s third-country duty, which still applies to the same goods from countries without a trade agreement. Import VAT is charged on top in both cases, on the customs value plus any duty.</p>
<h2>Proving U.S. origin</h2>
<p>The regulation uses the EU’s ordinary <b>non-preferential</b> origin rules (Union Customs Code, Articles 59 to 63) until preferential rules are agreed. A product made entirely in the U.S. qualifies; a product assembled from parts of several countries is of U.S. origin only if its last substantial, economically justified processing took place there. Customs can ask the importer to prove origin, so the buyer will want an origin statement from you backed by production records.</p>
<p>The goods must also be transported directly from the United States, or stay under customs supervision if they pass through another country, with nothing done to them on the way except keeping them in good condition or labeling. A U.S. product shipped from a warehouse in a third country can lose the zero rate.</p>
<h2>What still applies</h2>
<ul><li><b>Import VAT</b> at the rate of the member state where the goods are released, for example 19% in Germany, 20% in France and 21% in the Netherlands. A VAT-registered business buyer can normally deduct it.</li>
<li><b>Excise duties</b> on alcohol, tobacco and energy products.</li>
<li><b>Product rules:</b> CE marking and the EU safety and labeling laws for your product, and under the General Product Safety Regulation an EU-based responsible person for consumer products sold to EU consumers.</li>
<li><b>Trade defense:</b> anti-dumping and countervailing duties are separate from the customs duty and are not removed.</li>
<li>A customs declaration for every import.</li></ul>
<h2>How long it lasts and what could change it</h2>
<ul><li>The regulation applies until <b>December 31, 2029</b>. The Commission has to assess it by June 30, 2029 and may propose an extension.</li>
<li>The Commission can suspend the preferences, in whole or in part, if the United States does not implement the Joint Statement or undermines it.</li>
<li><b>Steel and aluminum:</b> if on December 31, 2026 the U.S. still charges more than 15% on EU steel and aluminum derivative products, the Commission can suspend the zero rate for U.S. goods in chapters 72 (iron and steel), 73 (articles of iron or steel) and 76 (aluminum). If you ship goods from these chapters, check for an implementing act in early 2027 before quoting delivered prices.</li>
<li>A safeguard allows suspension if U.S. imports rise enough to cause or threaten serious injury to an EU industry.</li></ul>
<h2>The other direction</h2>
<p>Under the Joint Statement the U.S. committed to a ceiling of 15% (or the normal rate if higher) on most EU goods, with steel and aluminum outside the ceiling. U.S. rates on EU goods changed several times in 2026, so check the HTS code and current Chapter 99 measures before importing from the EU. Our <a href="/hts-code-lookup/">HTS pages</a> show the U.S. general rate next to the EU’s third-country duty.</p>
""",
        "sources": [("Regulation (EU) 2026/1455 (EUR-Lex)", "https://eur-lex.europa.eu/eli/reg/2026/1455/oj/eng"),
                    ("European Commission: EU trade relations with the United States", "https://policy.trade.ec.europa.eu/eu-trade-relationships-country-and-region/countries-and-regions/united-states_en"),
                    ("European Parliament Research Service: Implementing the EU tariff commitments under the EU-US framework", "https://www.europarl.europa.eu/RegData/etudes/ATAG/2026/785687/EPRS_ATA(2026)785687_EN.pdf"),
                    ("EU TARIC consultation", "https://ec.europa.eu/taxation_customs/dds2/taric/taric_consultation.jsp"),
                    ("Union Customs Code, Regulation (EU) 952/2013", "https://eur-lex.europa.eu/eli/reg/2013/952/oj")],
    },
]


def build(pages, page, intro, others):
    idx = "/guides/"
    crumbs = [("/", "LoadAndDuty"), (idx, "Guides")]
    cards = "".join(f'<a class="card" href="{idx}{g["slug"]}/"><h3>{e(g["title"])}</h3><p class="note" style="margin:0">{e(g["desc"])}</p><span class="go">Read</span></a>' for g in GUIDES)
    body = intro("Freight and customs guides", "Plain-English explanations of the rules behind our calculators: freight class, dimensional weight, IFTA, tariffs and carrier checks.", crumbs)
    body += f'<section><div class="wrap"><div class="grid">{cards}</div></div></section>'
    pages[idx] = page(idx, "Freight and Customs Guides: freight class, DIM weight, IFTA, HTS | LoadAndDuty",
                      "Plain-English guides to freight class, dimensional weight, IFTA, HTS codes and import duty, fuel surcharges, container loading and carrier checks.", body, idx)
    for i, g in enumerate(GUIDES):
        u = f"{idx}{g['slug']}/"
        src = "".join(f'<li><a href="{s}" rel="noopener">{e(t)}</a></li>' for t, s in g["sources"])
        more = "".join(f'<li><a href="{idx}{x["slug"]}/">{e(x["title"])}</a></li>' for x in GUIDES if x is not g)
        body = intro(g["title"], e(g["desc"]), crumbs + [(u, g["short"])])
        body += f"""<section><div class="wrap"><div class="prose">{g["body"]}
<p><a class="btn" href="{g["tool"][0]}">{e(g["tool"][1])}</a></p>
<h2>Sources</h2><ul>{src}</ul>
<p class="note">Written and reviewed by <a href="https://sahirgur.com/" rel="author">Sahir Gür</a>, editor (<a href="/editorial-policy/">editorial policy</a>). Last reviewed {REVIEWED}. This guide is general information, not legal or tax advice.</p>
<h2>More guides</h2><ul>{more}</ul></div></div></section>"""
        pages[u] = page(u, f"{g['title']} | LoadAndDuty", g["desc"], body, idx)
    return len(GUIDES)

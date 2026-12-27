"""Written sections for the calculator pages with the most search impressions. Figures come from the sources named under each text."""

CHECKED = "2026-12-26"
MARGIN = "<style>.prose .tablewrap{margin:0 0 16px}</style>"


def src(*links, note="", checked=CHECKED):
    return ('<p class="note">Sources: ' + "; ".join(f'<a href="{u}" rel="noopener">{t}</a>' for u, t in links) + f". Checked {checked}.{note}</p>")


UPS_MEASURE = ("https://www.ups.com/us/en/support/shipping-support/shipping-dimensions-weight", "UPS, package dimensions and weight")
UPS_RATES = ("https://assets.ups.com/adobe/assets/urn:aaid:aem:356d938a-4f0a-4c71-b50e-bdd890f50b47/original/as/daily-rates-us-en.pdf", "UPS daily rates guide")
ROUNDING = ("https://finance.yahoo.com/news/ups-matches-fedex-dimensional-weight-115400231.html", "Supply Chain Dive, UPS and FedEx rounding, 2025")
CUBIC = ("https://www.supplychaindive.com/news/fedex-ups-cubic-surcharge-measurements-2026/809770/", "Supply Chain Dive, cubic size limits, 2026")
FEES = ("https://parcelratelab.com/additional-handling-surcharges-explained/", "Parcel Rate Lab, additional handling fees")
GRI27 = ("https://dclcorp.com/blog/shipping/2027-shipping-carrier-general-rate-increases/", "DCL Logistics, 2027 rate changes")
USPS_RULE = ("https://www.govinfo.gov/content/pkg/FR-2026-05-15/html/2026-09785.htm", "Federal Register, USPS final rule, May 15, 2026")

DIM = MARGIN + """<h2>Is your box too light for its size?</h2>
<p>Every box has a break-even weight. Below it you pay for space, above it you pay for pounds. With a divisor of 139, the line sits at about 12.4 pounds per cubic foot. Find your box in the table and compare the last column with your scale:</p>
<div class="tablewrap"><table><thead><tr><th>Box (inches)</th><th class="num">Cubic inches</th><th class="num">You pay for at least</th></tr></thead><tbody>
<tr><td>10 × 8 × 6</td><td class="num">480</td><td class="num">4 lb</td></tr>
<tr><td>12 × 10 × 8</td><td class="num">960</td><td class="num">7 lb</td></tr>
<tr><td>16 × 12 × 10</td><td class="num">1,920</td><td class="num">14 lb</td></tr>
<tr><td>20 × 16 × 12</td><td class="num">3,840</td><td class="num">28 lb</td></tr>
<tr><td>24 × 18 × 16</td><td class="num">6,912</td><td class="num">50 lb</td></tr></tbody></table></div>
<p>If your packed box is far below that number, a smaller box saves money. If it is above, stop trimming cardboard and look at your rate instead. The two smallest boxes are under one cubic foot, so USPS charges them by actual weight only. For small, light goods that is a real difference between USPS and the other two.</p>
<h2>What a tenth of an inch costs</h2>
<p>Take a box that measures 12.1 × 10.1 × 8.1 inches. Until August 2025, UPS rounded each side to the nearest inch and saw a 12 × 10 × 8 box: 7 lb. Now UPS and FedEx round every fraction up, and USPS has done the same since July 12, 2026. The box becomes 13 × 11 × 9 and bills at 10 lb. Nothing in it has changed.</p>
<p>The lesson is to measure the packed box, not the size printed on the carton. Carton makers often give inside dimensions, and tape, flaps and a bulging side add the fraction that pushes you to the next inch.</p>
<h2>What changed at USPS in 2026</h2>
<p>On July 12, 2026 USPS lowered its divisor from 166 to 139 for Priority Mail Express, Priority Mail, Ground Advantage and Parcel Select packages larger than one cubic foot (1,728 cubic inches). The same box now bills about 19% heavier than before, and all three big carriers price space the same way. UPS retail counters are the exception: they still divide by 166.</p>
<h2>Three ways to bring the number down</h2>
<ol><li><b>Cut the side that is just over a whole inch.</b> It costs a full inch of space for a sliver of cardboard.</li>
<li><b>Split or combine by testing, not by habit.</b> Two small boxes can bill less than one large box with empty corners, and the other way round. Enter both options above.</li>
<li><b>Ask for a higher divisor.</b> Contract customers can negotiate it. At 166 instead of 139, a 24 × 18 × 16 box drops from 50 lb to 42 lb.</li></ol>
<p>Each carrier adds its own rules for large boxes: <a href="/dim-weight-calculator/fedex/">FedEx</a> · <a href="/dim-weight-calculator/ups/">UPS</a> · <a href="/dim-weight-calculator/usps/">USPS</a> · <a href="/dim-weight-calculator/dhl/">DHL Express</a></p>
""" + src(UPS_MEASURE, UPS_RATES, ROUNDING, USPS_RULE, note=" Divisors are for U.S. domestic service; contracts may use others.")

FEDEX = MARGIN + """<h2>The two box sizes to stay under</h2>
<p>Since January 12, 2026, dimensional weight is only half of the size question at FedEx. Two volume limits now add a fee on top of the shipping rate:</p>
<ul><li><b>More than 10,368 cubic inches:</b> additional handling. In 2026 the list fee runs from $29.50 in zone 2 to $40.75 in zone 7 and beyond. From January 4, 2027 it is $31.75 to $43.75.</li>
<li><b>More than 17,280 cubic inches, or more than 110 lb:</b> the oversize charge, $255 to $330 in 2026. The package also bills at a minimum of 90 lb.</li></ul>
<p>The older limits on length and girth still apply next to these. A box can pass those and fail the new ones, which is how ordinary-looking cartons started to collect fees.</p>
<h2>One inch, two bills</h2>
<p>Picture a lamp shade that ships in a 24 × 20 × 22 inch carton and weighs 11 lb.</p>
<div class="tablewrap"><table><thead><tr><th>Carton</th><th class="num">Cubic inches</th><th class="num">Billable weight</th><th>Additional handling for volume</th></tr></thead><tbody>
<tr><td>24 × 20 × 22</td><td class="num">10,560</td><td class="num">76 lb</td><td>Yes, $29.50 to $40.75</td></tr>
<tr><td>24 × 20 × 21</td><td class="num">10,080</td><td class="num">73 lb</td><td>No</td></tr></tbody></table></div>
<p>One inch less padding saves three billable pounds and the whole fee. If you sell something bulky, multiply the outer sides of your carton today. Anything between 10,400 and 11,500 cubic inches is worth a talk with your box supplier.</p>
<h2>Dates for January 2027</h2>
<ul><li><b>January 4:</b> list rates rise by 5.9% on average, and more for packages of 1 to 5 lb.</li>
<li><b>January 18:</b> a package that gets additional handling because of its dimensions bills at 50 lb or more. The minimum was 40 lb.</li></ul>
<p>The second change hurts long, thin parcels most. Their dimensional weight is low, so the minimum sets the price.</p>
""" + src(CUBIC, FEES, GRI27, ROUNDING, note=" Fees are list prices before fuel and discounts; confirm them in the FedEx Service Guide.")

UPS = MARGIN + """<h2>Daily or retail: the same box, two weights</h2>
<p>UPS uses two divisors. An account with daily rates divides by 139, while the counter at a UPS Store divides by 166. Our 18 × 14 × 12 box is 22 lb on one and 19 lb on the other. Do not read that as a discount. The divisor sets the weight, and each rate card then puts its own price on that weight. Compare the final price, never the pounds.</p>
<h2>When a 13 lb tube bills as 50 lb</h2>
<p>A 50 × 6 × 6 inch tube has a dimensional weight of 13 lb. But its longest side is over 48 inches, so UPS adds an additional handling charge, and packages with that charge for their size have a minimum billable weight. Until December 20, 2026 it was 40 lb. Since December 21 it is <b>50 lb</b>. A 5 lb poster in that tube now ships at the rate for 50 lb, plus the fee.</p>
<p>These are the lines to check before you choose the packaging. The middle column brings the additional handling charge, the last one the large package surcharge:</p>
<div class="tablewrap"><table><thead><tr><th>Measure</th><th class="num">Extra handling over</th><th class="num">Large over</th></tr></thead><tbody>
<tr><td>Longest side</td><td class="num">48 in</td><td class="num">96 in</td></tr>
<tr><td>Second-longest side</td><td class="num">30 in</td><td class="num">–</td></tr>
<tr><td>Length plus girth</td><td class="num">105 in</td><td class="num">130 in</td></tr>
<tr><td>Volume</td><td class="num">10,368 in³</td><td class="num">17,280 in³</td></tr>
<tr><td>Actual weight</td><td class="num">50 lb</td><td class="num">110 lb</td></tr>
<tr><td>Minimum billable weight</td><td class="num">50 lb, for size</td><td class="num">90 lb</td></tr></tbody></table></div>
<p>Girth is twice the width plus twice the height. UPS charges one fee or the other, not both. Above 150 lb, 108 inches long or 165 inches of length plus girth, a package is over the maximum. Send that as <a href="/freight-class-calculator/">LTL freight</a> instead.</p>
<h2>How to measure so the invoice matches</h2>
<p>Since August 18, 2025, UPS rounds every fraction up: 11.1 inches counts as 12. One passage in its help pages still speaks of the nearest whole number, but the measuring instructions and the rate guide both say up. Measure at the widest points, and treat a poly mailer or an odd shape as the smallest box that would hold it.</p>
<p>If an invoice shows a higher weight than you entered, compare its dimensions with yours first. A difference of exactly one inch on one side usually means a bulge or a loose flap. A photo of the packed box with a tape measure is the best evidence you can keep for a dispute.</p>
""" + src(UPS_MEASURE, UPS_RATES, ("https://redstagfulfillment.com/ups-large-package-surcharge/", "Red Stag Fulfillment, UPS limits"), CUBIC, ROUNDING, GRI27,
          note=" Size limits are for U.S. domestic packages; confirm them in the UPS guide before you ship.")

HTS = MARGIN + """<h2>Why your search word may not be in the tariff</h2>
<p>The tariff schedule was written by customs officials, not by shops, so it avoids many everyday words. Search for “laptop” and you get only backpacks with a laptop pocket. The computer itself is a “portable automatic data processing machine”. When a search gives nothing useful, describe the object the way a customs officer would:</p>
<div class="tablewrap"><table><thead><tr><th>You say</th><th>The tariff says</th><th>Start at</th></tr></thead><tbody>
<tr><td>Laptop</td><td>Portable automatic data processing machine</td><td><a href="/hts/8471/">8471</a></td></tr>
<tr><td>Cell phone</td><td>Smartphones and other telephones for cellular networks</td><td><a href="/hts/8517/">8517</a></td></tr>
<tr><td>Couch</td><td>Seats, upholstered</td><td><a href="/hts/9401/">9401</a></td></tr>
<tr><td>Sneakers</td><td>Tennis shoes, basketball shoes, gym shoes, training shoes</td><td><a href="/hts/6402/">6402</a></td></tr>
<tr><td>Insulated bottle</td><td>Vacuum flasks and other vacuum vessels</td><td><a href="/hts/9617/">9617</a></td></tr></tbody></table></div>
<h2>The steel bottle that changed code</h2>
<p>Double-walled steel drinking bottles show how much a code can be worth. For years, U.S. customs rulings placed them with steel kitchen articles in heading 7323, at 2%. In July 2021, CBP revoked four of those rulings. A bottle with a vacuum between its walls is a vacuum vessel, it said, and belongs in heading 9617, at 7.2% for up to one liter.</p>
<p>On a $50,000 shipment the normal duty went from $1,000 to $3,600. The bottles were the same. Two things follow for your own product:</p>
<ul><li><b>Function can beat material.</b> “It is steel, so it goes in the steel chapter” sounds logical and was wrong here. Read the notes at the start of the section and chapter, because they say what is excluded.</li>
<li><b>Old answers expire.</b> A code from a supplier, a competitor or a five-year-old invoice may have been right once. Check it again before every new product line.</li></ul>
<h2>Find the code in four questions</h2>
<ol><li><b>What is it?</b> Look for a heading that names the product. A specific name comes before a general one.</li>
<li><b>What is it made of?</b> For clothing, shoes, bags and housewares, the material often decides the line and the rate.</li>
<li><b>What does it do, and for whom?</b> Some lines depend on use, size, value or whether it is for men, women or children.</li>
<li><b>Which line is left?</b> Go down one level at a time and compare only lines at the same level. “Other” is a real answer, but it should be your last one.</li></ol>
<p>Then search <a href="https://rulings.cbp.gov/home" rel="noopener">CROSS</a>, the public database of customs rulings, for your product. A ruling on something nearly identical is the best free evidence you can find.</p>
<h2>When it pays to ask CBP</h2>
<p>If two codes both look right and the duty differs, ask for a binding ruling. You describe the product, its materials and its main use, and suggest a code with your reasons. One request can cover up to five items of the same kind. The usual answer comes within 30 days, or about 90 if it goes to headquarters. It is for goods you have not imported yet, so ask before you place the order, not when the container is at sea.</p>
"""
HTS_SRC = src(("https://open-gov.usebase.io/rulings/H303684", "CBP ruling H303684"),
              ("https://www.strtrade.com/trade-news-resources/str-trade-report/trade-report/2021_/july_/classification-change-duty-increase-for-beverage-containers", "Sandler, Travis &amp; Rosenberg, beverage containers"),
              ("https://www.cbp.gov/sites/default/files/assets/documents/2023-Sep/ICP-CBP-Rulings-Program-20%20Sept%202023-PBRB%20approved%20aak%20FINAL.pdf", "CBP, the rulings program"))


def diesel(now, ago4, latest):
    """National diesel page: how the weekly price reaches a freight bill. now and ago4 are U.S. averages."""
    sc = lambda p: max(0, (p - 1.25) / 6.5)  # noqa: E731
    d = (sc(ago4) - sc(now)) * 1000
    move = ("lower" if d > 0 else "higher")
    return MARGIN + f"""<h2>What this week’s price does to a freight bill</h2>
<p>Most truckload contracts turn the Monday price into a surcharge per mile. Take a common example, a base price of $1.25 and 6.5 miles per gallon. At ${now:.3f} the surcharge is ${sc(now):.3f} a mile. Four weeks earlier, at ${ago4:.3f}, it was ${sc(ago4):.3f}. On a 1,000-mile load the surcharge is ${abs(d):.0f} {move} than it was then.</p>
<p>Whether you see that change depends on the contract. Look for three things:</p>
<ul><li><b>Which Monday counts.</b> Some contracts use the price on the pickup date, others the week or even the month before. When prices move fast, that delay is worth more than a small change in the rate.</li>
<li><b>Which region.</b> The national average and the regional price can be far apart, as the table above shows. The contract should name one.</li>
<li><b>Whether there is a surcharge at all.</b> A spot rate is often one all-in figure. Ask what fuel price the carrier had in mind when it quoted.</li></ul>
<h2>Why diesel was so expensive in 2026</h2>
<p>The Energy Information Administration points to three causes. Supply from the Middle East was disrupted and less oil moved through the Strait of Hormuz, with 10.9 million barrels a day shut in at the peak in May. Refineries around the world ran at low rates in the spring, which raised their margins, and diesel margins rose more than gasoline margins. And buyers abroad wanted more U.S. diesel, while stocks at home were low over the summer.</p>
<p>In its December 2026 outlook the agency expects some relief, but no return to the old price:</p>
<div class="tablewrap"><table><thead><tr><th>EIA outlook, December 2026</th><th class="num">Q1</th><th class="num">Q2</th><th class="num">Q3</th><th class="num">Q4</th><th class="num">Year</th></tr></thead><tbody>
<tr><td>2025</td><td class="num">$3.63</td><td class="num">$3.55</td><td class="num">$3.76</td><td class="num">$3.70</td><td class="num">$3.66</td></tr>
<tr><td>2026</td><td class="num">$4.05</td><td class="num">$5.37</td><td class="num">$5.57</td><td class="num">$5.87</td><td class="num">$5.21</td></tr>
<tr><td>2027, forecast</td><td class="num">$4.94</td><td class="num">$4.59</td><td class="num">$4.57</td><td class="num">$4.53</td><td class="num">$4.66</td></tr></tbody></table></div>
<p>A forecast is not a budget. If you price a yearly contract, work it out at $4.66 and again at a price one dollar higher. If the second result loses money, you need a surcharge clause, not a better guess.</p>
<h2>The cheapest pump is not always the cheapest fuel</h2>
<p>Crude oil has made up about half of the pump price over the past twenty years. Refining, distribution and taxes make up the rest. Federal tax is 24.4 cents a gallon, and state taxes and fees averaged 35.86 cents in January 2026, with large differences between states. For an interstate truck, those state taxes are settled later through <a href="/ifta-calculator/">IFTA</a>, by the miles driven in each state and not by where you filled up.</p>
<p>So compare prices without state tax. Say one stop charges $4.70 with 60 cents of state tax in it, and the next charges $4.60 with 20 cents. The first is really $4.10 and the second $4.40. The more expensive sign is the better place to fill the tank. The <a href="/ifta-fuel-tax-rates/">rates for every state</a> are in our IFTA table.</p>
<p>California and the rest of the West Coast stay high for another reason. Few pipelines connect them to the refineries on the Gulf Coast, which make about half of U.S. diesel, so a problem at one local refinery is expensive to fix from outside.</p>
""" + src(("https://www.eia.gov/outlooks/steo/pdf/steo_full.pdf", "EIA, Short-Term Energy Outlook, December 2026"),
          ("https://www.eia.gov/energyexplained/diesel-fuel/factors-affecting-diesel-prices.php", "EIA, factors affecting diesel prices"),
          ("https://eia.gov/energyexplained/diesel-fuel/prices-and-outlook.php", "EIA, diesel prices and taxes"),
          note=f" The surcharge example uses the price of {latest} and updates every week; the forecast is from December 2026.")

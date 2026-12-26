"""Written country sections for the freight forwarder directory. Every figure comes from the source named under the text."""

CHECKED = "2026-12-26"


def src(*links):
    return ('<p class="note">Sources: ' + "; ".join(f'<a href="{u}" rel="noopener">{t}</a>' for u, t in links)
            + f". Checked {CHECKED}. General information, not legal advice.</p>")


UCC18 = ("https://www.legislation.gov.uk/eur/2013/952/article/18", "Union Customs Code, Article 18")
UCC170 = ("https://legislation.gov.uk/eur/2013/952/article/170/2013-10-09", "Union Customs Code, Article 170")
CMS = ("https://cms.law/fr/fra/a-la-une/le-nouveau-contrat-type-de-commission-de-transport-focus-sur-les-clauses-limitatives-de-responsabilite", "CMS, liability limits in the French model contract")
ASSOLOMBARDA = ("https://www.assolombarda.it/servizi/mobilita-e-trasporti/informazioni/normativa-trasporto-merci-novita-su-responsabilita-del-vettore-per-danni-alle-cose-trasportate-e-sul-contratto-di-spedizione", "Assolombarda, carrier and forwarder liability")
OPWS = ("https://allcom.gdynia.pl/wp-content/uploads/2023/06/OPWS-2022-pol-i-ang.pdf", "OPWS 2022, Polish and English text")
ADSP = ("https://a.storyblok.com/f/296214567212766/x/51b0c93373/adsp-2017.pdf", "ADSp 2017, English text")
FENEX = ("https://scangl.com/media/nsopbvda/dutch-forwarding-conditions_01-may-2018-eng.pdf", "Dutch Forwarding Conditions, 1 May 2018")
HHLA = ("https://report.hhla.de/annual-report-2025/management-report/economic-report/economic-environment/sector.html", "HHLA annual report 2025, port volumes")

NETHERLANDS = """<h2 style="margin-top:32px">Why so much European freight has a Dutch forwarder on the paperwork</h2>
<p>Rotterdam handled 14.2 million TEU in 2025, more than Antwerp-Bruges or Hamburg, and many of those boxes are on their way to buyers in other countries. That shapes the local trade. A forwarder here may be asked to clear goods for a customer in another country and send them on by truck, barge or rail the same week. When you ask for a quote, say where the goods finally go, not only that they land in Rotterdam. The answer changes the customs procedure, the VAT and the truck.</p>
<h2>The import VAT question to settle first</h2>
<p>Goods from outside the EU normally trigger Dutch VAT at the moment of import. You can deduct it later, but the money leaves your account first. A business with an <b>Article 23 permit</b> reports the import VAT in its VAT return instead and deducts it in the same return, so nothing is paid in advance. The permit suits companies that import regularly.</p>
<p>A company from outside the EU usually needs a fiscal representative to use the scheme, and many Dutch forwarders offer this or work with a firm that does. It is worth asking about before you compare freight rates: on a container worth €50,000 with 21% VAT, the difference is at least €10,500 of cash tied up until the refund.</p>
<h2>What a Dutch forwarder pays if your goods are lost</h2>
<p>Look at the foot of the quote. If it refers to the <b>Dutch Forwarding Conditions</b> (also called the FENEX conditions), you are agreeing to these terms:</p>
<ul><li>The forwarder is liable only if you prove it or its staff were at fault.</li>
<li>Compensation stops at 4 SDR per kilogram and 10,000 SDR per event. The SDR is the IMF’s currency unit, used in most transport law.</li>
<li>Insurance is arranged only on your written order, with the goods and the insured value stated. Writing the value on the booking is not enough.</li>
<li>Claims prescribe after nine months, and disputes go to FENEX arbitration rather than to a court.</li></ul>
<p>So 200 kg of electronics worth €40,000 would bring at most 800 SDR. For light, valuable goods, order the insurance in writing with the booking.</p>
<h2>Before you book</h2>
<ol><li>Ask who will be the declarant. An importer with no EU establishment generally cannot file the import declaration itself and needs a representative that is established in the EU.</li>
<li>Ask for terminal handling, customs clearance and delivery as separate lines. Quotes that show only the ocean rate are hard to compare.</li>
<li>Work out the volume with the <a href="/cbm-calculator/">CBM calculator</a>, so that every forwarder prices the same shipment.</li></ol>
""" + src(HHLA, FENEX, ("https://www.kvk.nl/en/international/all-about-vat-and-international-business", "KVK, VAT and international business"),
          ("https://www.avalara.com/vatlive/en/country-guides/europe/netherlands/netherlands-import-vat-deferment.html", "Avalara, Dutch import VAT deferment"), UCC18, UCC170)

ITALY = """<h2 style="margin-top:32px">Two Italys on the freight map</h2>
<p>Italian ports moved 12.8 million TEU in 2025, but 44% of those containers only changed ships. Gioia Tauro, the largest port with 4.49 million TEU, handled transhipment and nothing else. If your goods are going to an Italian address, the names on your quote will be different ones:</p>
<div class="tablewrap"><table><thead><tr><th>Port</th><th class="num">Containers for the hinterland, 2025 (TEU)</th><th class="num">Transhipment (TEU)</th></tr></thead><tbody>
<tr><td>Genoa</td><td class="num">2,194,024</td><td class="num">215,112</td></tr>
<tr><td>La Spezia</td><td class="num">1,120,813</td><td class="num">96,648</td></tr>
<tr><td>Livorno</td><td class="num">626,838</td><td class="num">99,830</td></tr>
<tr><td>Trieste</td><td class="num">536,926</td><td class="num">144,791</td></tr>
<tr><td>Gioia Tauro</td><td class="num">0</td><td class="num">4,490,566</td></tr></tbody></table></div>
<p>For a buyer near Milan or Turin, ask for a price through Genoa and one through La Spezia. For the north-east, add Trieste. The ocean rates may be close while the truck to your door is not.</p>
<h2>Is your forwarder an agent or a carrier?</h2>
<p>Italian law treats these as two roles, and the difference decides who pays when something goes wrong. A <i>spedizioniere</i> is an agent: it undertakes to conclude the transport contracts for you, not to move the goods. If it agrees to carry them itself or through others for a fee, Article 1741 of the Civil Code gives it the duties of a carrier as well, a role lawyers call <i>spedizioniere-vettore</i>.</p>
<p>A reform in force since 14 January 2022 made three points clearer:</p>
<ul><li><b>Limits.</b> A forwarder acting as carrier has the carrier’s limits: €1 per kilogram on domestic road transport and 8.33 SDR per kilogram on international road transport. Where several modes were used and nobody can show where the damage happened, the limit is €1 per kilogram inside Italy and €3 internationally.</li>
<li><b>Insurance.</b> The forwarder must insure the goods only if you ask for it.</li>
<li><b>Unpaid invoices.</b> The forwarder has a lien on goods in its hands for its fees and for the duties it paid for you. A dispute over an old invoice can hold up a new shipment.</li></ul>
<p>One euro per kilogram is very little for what Italy is best known for. A 300 kg pallet of leather bags lost between Florence and Milan would bring €300, unless the forwarder acted with gross negligence or intent. Exporters of fashion, wine or machinery should ask for cargo insurance in writing every time, also for the domestic leg.</p>
<h2>Questions for an Italian forwarder</h2>
<ol><li>Are you quoting as agent or as carrier? Ask for the answer in the quote itself.</li>
<li>Which port is the price based on, and what does the other one cost?</li>
<li>Is cargo insurance included, for what value, and does it cover collection inside Italy?</li>
<li>Who pays the duty and VAT at import, and when do you want it back from me?</li></ol>
<p>Shipping from Italy to the United States? <a href="/hts-code-lookup/">Look up the HTS code</a> before you ask for a door-to-door price, so that the duty is in your calculation from the start.</p>
""" + src(("https://www.shippingitaly.it/wp-content/uploads/2026/05/I-NUMERI-DEI-PORTI-ITALIANI.pdf", "Shipping Italy, port figures for 2025"),
          ("https://www.klgates.com/thought-leadership/The-Italian-Reform-of-Transport-and-Freight-Forwarding-Contracts-4-8-2022", "K&amp;L Gates, the Italian reform"), ASSOLOMBARDA,
          ("https://www.brocardi.it/codice-civile/libro-quarto/titolo-iii/capo-ix/sezione-iii/art1737.html", "Italian Civil Code, Article 1737"))

FRANCE = """<h2 style="margin-top:32px">In France, forwarder is a registered profession</h2>
<p>France regulates who may organise freight. A company that arranges transport in its own name and chooses the carriers is a <b>commissionnaire de transport</b>, and it must be entered in a register kept by the regional prefect. To get in, the person who runs the activity needs a certificate of professional capacity, and the managers must have a clean record. A registered company receives a <i>certificat d’inscription</i>.</p>
<p>The rule covers four kinds of work: groupage, chartering, town offices that collect parcels for other carriers, and the organisation of transport to or from mainland France. That gives you an easy first check. Ask for the certificate. A registered commissionnaire has one.</p>
<p>You will also meet the word <i>transitaire</i>. It is commonly used for a firm that carries out set tasks, such as customs clearance at the port, on your instructions. A commissionnaire promises a result and answers for the carriers it picked. If a quote covers the whole journey, make sure it comes from the second kind.</p>
<h2>What the standard contract pays</h2>
<p>When you have not signed other terms, a model contract set by decree in 2013 applies. For its own mistakes, a commissionnaire pays up to €20 per kilogram of missing or damaged goods, and not more than €5,000 for each tonne of the shipment. The second limit is the one people miss:</p>
<div class="tablewrap"><table><thead><tr><th>Shipment of 500 kg</th><th class="num">At €20 per kg</th><th class="num">Limit for the shipment</th><th class="num">You receive at most</th></tr></thead><tbody>
<tr><td>50 kg damaged</td><td class="num">€1,000</td><td class="num">€2,500</td><td class="num">€1,000</td></tr>
<tr><td>Everything lost</td><td class="num">€10,000</td><td class="num">€2,500</td><td class="num">€2,500</td></tr></tbody></table></div>
<p>If the fault lies with a carrier the commissionnaire hired, the carrier’s own limits apply. For a delay, compensation stops at the forwarder’s fee. If a delivery date matters, for a trade fair or a season, write it into the order and agree what happens if it is missed.</p>
<h2>Import VAT no longer passes through the forwarder</h2>
<p>Since 1 January 2022, import VAT in France is reported on the VAT return, automatically and without a request. For this you need a valid French VAT number at the time of clearance, and that includes foreign companies. A business from outside the EU generally also needs a tax representative in France, unless its country has a mutual assistance agreement with France. Get the number before the goods sail, because no forwarder can replace it for you.</p>
<h2>Before you book</h2>
<ol><li>Ask for the <i>certificat d’inscription</i> and check that the company name matches the quote.</li>
<li>Give the forwarder your French VAT number and EORI number with the booking.</li>
<li>Ask for insurance on the full value when the goods are worth more than €5 per kilogram, which is nearly everything except raw materials.</li></ol>
""" + src(("https://www.guadeloupe.developpement-durable.gouv.fr/IMG/pdf/notice_explicative_commissionnaire.pdf", "French transport ministry, registration notice"), CMS,
          ("https://www.douane.gouv.fr/actualites/partir-du-1er-janvier-2022-autoliquider-sa-tva-limportation-devient-obligatoire-et", "French customs, import VAT since 2022"),
          ("https://www.douane.gouv.fr/fiche/identification-la-tva-et-representation-fiscale", "French customs, tax representation"))

MALAYSIA = """<h2 style="margin-top:32px">Forwarder and customs agent are not the same thing</h2>
<p>In Malaysia, “forwarding agent” is used for almost anyone who helps move goods. The legal line is drawn elsewhere. Only a person approved under <b>section 90 of the Customs Act 1967</b> may carry out customs transactions for somebody else. Shipping agents, forwarding agents and freight forwarders can all hold that approval. A company without it has to pass your papers to an agent that does.</p>
<p>Either way, you should know whose name is on the declaration. Ask one direct question: “Do you hold a section 90 approval yourself, and if not, which agent will declare my goods?”</p>
<p>Using an agent is not compulsory. Malaysia has told the World Trade Organization’s trade facilitation database that customs brokers are not mandatory. For a first shipment, an agent is still the safer choice, because a wrong tariff code or value is your problem as the importer.</p>
<h2>Why there are few new licences</h2>
<p>The approval has been hard to get. Customs guidelines published in 2015 said that approvals for new forwarding agents had been frozen since October 2007, except for companies with integrated logistics (IILS) status. The same guidelines asked for paid-up capital of at least RM100,000 from a limited company.</p>
<p>Ownership matters too. According to the forwarders’ federation in 2021, licences registered after 1990 need 51% Bumiputera equity, those from 1976 to 1990 need 30%, and older ones have no requirement. The deadline for companies that had an exemption was moved several times, the last time we found to December 2022. If you plan to open a forwarding business, ask the Royal Malaysian Customs Department for the current rule.</p>
<h2>Port Klang or Tanjung Pelepas?</h2>
<p>Malaysia has two very large container ports. Port Klang, next to Kuala Lumpur, handled a record 15.14 million TEU in 2025, and 8.41 million of those were transhipped to other ships. Tanjung Pelepas, in Johor beside Singapore, handled 14.03 million.</p>
<p>The size of a port says little about how it suits you. A factory in Selangor ships through Port Klang. A factory in Johor should ask for prices through Tanjung Pelepas, Pasir Gudang and Singapore, because the shortest truck route and the best sailing are not always at the same port.</p>
<h2>What to ask for in the quote</h2>
<ol><li>The name of the section 90 agent.</li>
<li>Service tax. Agents approved under section 90 must be registered for it, whatever their turnover, so ask whether the price includes it.</li>
<li>Port, documentation and haulage charges as separate lines.</li>
<li>The volume used for the price. Check it with the <a href="/cbm-calculator/">CBM calculator</a> before you agree to a shared container.</li></ol>
<p>For goods going to the United States, the buyer’s duty depends on the tariff code and on Malaysia as country of origin. <a href="/landed-cost-calculator/">Estimate the landed cost</a> before you fix the selling price.</p>
""" + src(("https://ccs-co.com/wp-content/uploads/135.1-Guide-on-Custom-Agent-2022_08_09.pdf", "Customs guide on customs agents, 2022"),
          ("https://tfadatabase.org/en/members/malaysia/article-10-6-2", "WTO trade facilitation database, Malaysia"),
          ("https://www.ctim.org.my/file/news/50/03478_e-CTIM%20TECH-IT%2054-2015%20-Guidelines%20on%20Customs%20Agent%20under%20Section%2090%20of%20the%20Customs%20Act%201967.pdf", "CTIM, section 90 guidelines, 2015"),
          ("https://theedgemalaysia.com/article/cover-story-regulatory-uncertainties-clogging-economic-arteries", "The Edge Malaysia, October 2021"),
          ("https://www.mof.gov.my/portal/en/news/press-citations/freight-forwarders-given-till-december-2022-to-meet-bumiputera-equity-requirement-tengku-zafrul", "Ministry of Finance, equity deadline"),
          ("https://www.thestar.com.my/business/business-news/2026/01/02/port-klang-ptp-set-new-container-handling-records-in-2025", "The Star, 2025 port volumes"),
          ("https://www.malaymail.com/news/malaysia/2026/03/16/loke-port-klang-hits-record-1514-million-teus-in-2025-as-new-pka-annex-opens/212867", "Malay Mail, Port Klang transhipment"))

POLAND = """<h2 style="margin-top:32px">Check the licence first</h2>
<p>A company that arranges road transport for others in Poland needs a licence for <b>pośrednictwo przy przewozie rzeczy</b>, which means intermediation in the carriage of goods. It covers domestic and international transport. The local authority where the company is based issues it, and the conditions show what it is worth to you:</p>
<ul><li>the managers have no convictions for the offences listed in the law,</li>
<li>at least one person who runs the transport holds a certificate of professional competence,</li>
<li>the company can show €50,000 in funds or assets.</li></ul>
<p>The licence runs for 2 to 50 years, so ask for a copy and look at the end date. It does not allow the company to drive the goods itself. That takes a separate permit, held by the carrier whose name should be on your consignment note.</p>
<p>This matters most when a cheap truck is offered by a company you have never heard of. Before you hand over the goods, check the licence, ask for the insurance policy, and call the number on the company’s own website rather than the one in the email.</p>
<h2>The two-SDR surprise</h2>
<p>Many Polish forwarders work on the <b>OPWS 2022</b>, the general conditions written by the Polish Chamber of Freight Forwarding and Logistics. Its limits are low compared with its neighbours:</p>
<ul><li>2 SDR per kilogram and 50,000 SDR per event. In Germany the usual figure is 8.33 SDR per kilogram.</li>
<li>Notice of damage within 7 days of delivery. After that, the damage is presumed not to have happened during the forwarding.</li>
<li>Complaints in writing, with the documents attached. A complaint without them can be ignored.</li>
<li>Cargo insurance only on your explicit written order.</li></ul>
<p>In practice this means opening the boxes the day they arrive. Photograph the pallet before the driver leaves, write any damage on the consignment note, and send the complaint the same week.</p>
<h2>Gdańsk has changed the route</h2>
<p>Goods for Poland no longer have to come through Hamburg or Rotterdam. Gdańsk handled almost 2.8 million TEU in 2025, 23% more than the year before. For a buyer in Warsaw or Łódź, ask for two prices: direct to Gdańsk, and through a German port with a truck to the door. Compare the total days as well as the money.</p>
<p>A company that is an active VAT payer in Poland can also settle import VAT in its VAT return instead of paying it at the border. The tax and customs offices must be told at least six days before the first import, and a licensed customs representative can handle the declarations. Ask the forwarder whether it works with this procedure, known as Article 33a.</p>
""" + src(("https://bip.krakow.pl/uslugi/KM-45", "City of Kraków, forwarding licence"), OPWS, ADSP, HHLA,
          ("https://www.ggi.com/news/indirect-taxes/simplified-procedure-for-import-of-goods-article-33a-of-the-polish-vat-act", "GGI, Article 33a of the Polish VAT Act"))

GERMANY = """<h2 style="margin-top:32px">Four letters on every German quote: ADSp</h2>
<p>Quotes from a German <i>Spediteur</i> usually carry a line saying that the company works on the basis of the ADSp 2017. These are the German Freight Forwarders’ Standard Terms and Conditions. They are written for business customers and do not apply to consumers. The parts worth knowing before something goes wrong:</p>
<ul><li><b>Goods lost or damaged in transport:</b> 8.33 SDR per kilogram.</li>
<li><b>Journeys that include a sea leg:</b> 2 SDR per kilogram when nobody can show where the damage happened. Think of a sealed container from Shanghai to Stuttgart that is opened at the end with broken goods inside.</li>
<li><b>Goods in storage:</b> 8.33 SDR per kilogram, up to €35,000 per case. If you keep stock worth more in a forwarder’s warehouse, you can agree a higher value for an extra fee.</li>
<li><b>Large losses:</b> €1.25 million per case or 2 SDR per kilogram, whichever is higher.</li></ul>
<p>Clause 28 gives you a useful right. The forwarder must have liability insurance, must prove it when you ask, and may rely on these limits only if the cover was in place when you placed the order. Ask for the certificate with your first booking.</p>
<h2 id="compare">The same lost pallet in five countries</h2>
<p>Suppose a 500 kg pallet disappears and its value is higher than any of the limits. This is the most you could claim under each country’s usual terms, if you have no cargo insurance:</p>
<div class="tablewrap"><table><thead><tr><th>Country</th><th>Usual terms</th><th>Limit</th><th class="num">For 500 kg</th></tr></thead><tbody>
<tr><td>Germany</td><td>ADSp 2017, land transport</td><td>8.33 SDR per kg</td><td class="num">4,165 SDR</td></tr>
<tr><td><a href="/freight-forwarders/france/">France</a></td><td>Model contract, forwarder’s own fault</td><td>€20 per kg, €5,000 per tonne of shipment</td><td class="num">€2,500</td></tr>
<tr><td><a href="/freight-forwarders/netherlands/">Netherlands</a></td><td>Dutch Forwarding Conditions</td><td>4 SDR per kg, 10,000 SDR per event</td><td class="num">2,000 SDR</td></tr>
<tr><td><a href="/freight-forwarders/poland/">Poland</a></td><td>OPWS 2022</td><td>2 SDR per kg, 50,000 SDR per event</td><td class="num">1,000 SDR</td></tr>
<tr><td><a href="/freight-forwarders/italy/">Italy</a></td><td>Civil Code, forwarder acting as carrier on a domestic road trip</td><td>€1 per kg</td><td class="num">€500</td></tr></tbody></table></div>
<p>The SDR is a currency unit published by the International Monetary Fund. Your contract can set other limits, and international road transport has its own rule, 8.33 SDR per kilogram under the CMR convention. The point of the table is simple: the forwarder’s liability is not insurance.</p>
<h2>Import VAT: ask about the deferment account</h2>
<p>Without a deferment account (<i>Aufschubkonto</i>), German import VAT is due immediately. With one, it is due on the 26th day of the second month after the import. Goods cleared on 3 March are then paid for on 26 May, and by that time you may already have deducted the VAT.</p>
<p>The local main customs office approves the account. According to the chamber of commerce in Magdeburg, an account for import VAT without a security deposit is now open to companies with few imports too, if they pay on average at least €10,000 of import VAT a month. If you do not have an account, ask the forwarder what it charges for advancing the VAT.</p>
<h2>Hamburg, Bremerhaven or Rotterdam?</h2>
<p>Hamburg handled 8.3 million TEU in 2025, 7.3% more than in 2024. For customers in the west, along the Rhine, Rotterdam can be the closer port, and a German forwarder will quote it if you ask. For the east and for Bavaria, compare the rail connection from Hamburg with the truck. Always ask for the price to your door, since the cheaper port is not always the cheaper route.</p>
""" + src(ADSP, CMS, FENEX, OPWS, ASSOLOMBARDA, ("https://www.gesetze-im-internet.de/ustg_1980/__21.html", "German VAT Act, section 21"),
          ("https://www.ihk.de/magdeburg/international/neu-zollinformationen/export-und-import/handel-mit-drittlaendern/basisinformationen-einfuhr/aufschubkonten-fuer-die-einfuhrumsatzsteuer-5571880", "IHK Magdeburg, deferment accounts"), HHLA)

WRITTEN = {"NL": NETHERLANDS, "IT": ITALY, "FR": FRANCE, "MY": MALAYSIA, "PL": POLAND, "DE": GERMANY}

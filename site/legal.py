"""Legal pages for the website and the LoadAndDuty app: privacy, terms, cookies, data processing and sub-processors."""

EFFECTIVE = "8 December 2026"
CONTACT = '<a href="mailto:info@loadandduty.com">info@loadandduty.com</a>'
COMPANY = ("ZAL Enterprise Ltd (trading as Zync AI Labs), a company registered in England and Wales under number 17616821, "
           "registered office 128 City Road, London, EC1V 2NX, United Kingdom")

SUBPROCESSORS = [
    ("DigitalOcean, LLC", "Hosting of the LoadAndDuty app and its database", "Frankfurt, Germany (EU)", "Account details, job files and documents, usage records"),
    ("Anthropic, PBC", "AI reviews of product descriptions and reading of uploaded documents", "United States", "The text you ask the AI to review; the content of documents you ask it to check"),
    ("Resend, Inc.", "Sending account emails (address confirmation, password reset)", "European Union (Ireland) and United States", "Name and email address"),
    ("Hostinger International Ltd", "Hosting of the loadandduty.com website", "European Union", "Standard web server logs"),
    ("Google LLC / Google Ireland Ltd", "Website analytics and advertising (website only, not the app)", "European Union and United States", "Cookie identifiers, IP address, device information, subject to consent where required"),
]


def _prose(html):
    return f'<section><div class="wrap"><div class="prose">{html}<p class="note">Effective {EFFECTIVE}.</p></div></div></section>'


def privacy():
    return _prose(f"""
<h2>Who we are</h2>
<p>LoadAndDuty (the website loadandduty.com and the app at app.loadandduty.com) is operated by {COMPANY}. We are the controller of the personal data described here, except for data our business customers upload about their own clients, for which we act as their processor (see the <a href="/dpa/">Data Processing Addendum</a>). Questions or requests: {CONTACT}.</p>

<h2>What we collect and why</h2>
<h3>Website visitors</h3>
<ul><li><b>Calculators that run in your browser</b> (freight class, pallet, CBM, dimensional weight and similar): what you type stays in your browser and is not sent to us.</li>
<li><b>Free tools that run on our servers</b> (HS code search, container loading calculator, landed cost calculator): what you type is sent to our app to calculate the answer and is not stored. To apply the daily free allowance we keep a keyed, one-way hash of your IP address for the day; it cannot be turned back into the address and is deleted after three days. If you ask for an AI review, your product description is sent to our AI provider to produce it.</li>
<li><b>Analytics and advertising</b>: Google Analytics and Google AdSense, described under <a href="/cookies/">Cookies</a>. In the UK, the EEA and Switzerland they only use cookies after you consent.</li>
<li><b>Server logs</b>: our hosting providers keep standard logs (IP address, time, page requested, browser) for security and to keep the service running.</li></ul>
<h3>App users</h3>
<ul><li><b>Account details</b>: your name, email address, password (stored only as a salted hash), language and role; for the account, its name and, if you add them, billing details such as legal name, tax number, address and billing email. We use them to provide the service under our contract with you.</li>
<li><b>Content you put in the app</b>: job files, notes, classification decisions, landed cost and load plan calculations, and documents you upload (such as invoices, packing lists and bills of lading). We store and process them only to provide the service to your organisation. Only users of your organisation can see them.</li>
<li><b>Usage records</b>: when you signed in, and how many AI reviews, document checks and automatic load placements your organisation used, to apply allowances and keep the service secure.</li>
<li><b>Product usage events in the app</b>: which screens you open, which actions you run (for example “optimise load plan”), whether a request failed and how long it took. We record names, counts and timings only, never what you type, your product descriptions or your documents, and no IP address. We use them to find what is hard to use or broken and to decide what to improve, on the basis of our legitimate interest in running and improving the service.</li>
<li><b>Emails we send</b>: confirmation of your email address and password-reset links. We do not send marketing emails without your consent.</li></ul>

<h2>Legal bases</h2>
<p>We process personal data to perform our contract with you (providing the app), for our legitimate interests (keeping the service secure, preventing abuse of free allowances, improving the service, and handling business contacts), to comply with legal obligations (for example accounting and tax records), and with your consent where the law requires it (non-essential cookies).</p>

<h2>Who we share it with</h2>
<p>We use the service providers listed on the <a href="/subprocessors/">sub-processors page</a> to host the app, run AI reviews and send emails. They process data on our instructions under written agreements. We do not sell personal data. We may disclose data where the law requires it.</p>

<h2>International transfers</h2>
<p>The app and its database are hosted in Frankfurt, Germany. Some providers, such as our AI provider, process data in the United States. Where data leaves the UK or the EEA, we rely on adequacy regulations or the appropriate safeguards, such as the UK International Data Transfer Addendum and the EU Standard Contractual Clauses.</p>

<h2>How long we keep it</h2>
<ul><li>Account details and content: for as long as the account is open. When an account is closed, we delete its content within 30 days, unless you ask us to export it first.</li>
<li>Billing records: six years, as UK law requires.</li>
<li>Free-tool allowance hashes: three days. Server logs: up to 90 days. Product usage events in the app: 180 days.</li>
<li>Email confirmation and password-reset links expire after 72 hours and one hour.</li></ul>

<h2>Security</h2>
<p>Connections use TLS. Passwords are stored as salted PBKDF2 hashes. Each organisation’s data is kept separate and access is limited to its own users. Our hosting provider encrypts stored data and keeps backups.</p>

<h2>Your rights</h2>
<p>You can ask for access to your personal data, correction, deletion, restriction, a copy in a portable format, and you can object to processing based on legitimate interests or withdraw consent at any time. Write to {CONTACT}; we answer within one month. If you are not satisfied, you can complain to the UK Information Commissioner’s Office (<a href="https://ico.org.uk/make-a-complaint/">ico.org.uk</a>) or the data protection authority where you live. Users in Türkiye also have the rights in Article 11 of the Personal Data Protection Law No. 6698 (KVKK) and can use them by writing to the same address.</p>
<p>If your organisation uploaded data about you to the app, please contact that organisation first; we will help them answer you.</p>

<h2>Children</h2>
<p>LoadAndDuty is a business tool and is not meant for anyone under 18.</p>

<h2>Changes</h2>
<p>We will post changes here and, if they matter, tell app users by email before they take effect.</p>""")


def terms():
    return _prose(f"""
<h2>1. Who we are and what these terms cover</h2>
<p>These terms govern your use of the LoadAndDuty website and app (the “Service”), provided by {COMPANY} (“we”, “us”). By using the free tools or creating an account you agree to them. If you use the Service for a company, you confirm that you may accept these terms for it, and “you” means that company and its users.</p>

<h2>2. The Service</h2>
<p>LoadAndDuty provides tariff classification help, duty and landed cost estimates, container and truck load plans, document checks and job files for customs brokers, freight forwarders and importers. Free tools on the website have a daily allowance. The app is available with a free trial, a free plan and paid plans described on the <a href="/pricing/">pricing page</a>.</p>

<h2>3. Not professional or legal advice</h2>
<p>Results are estimates to support your own work. Tariff classification, duty and tax amounts, origin and the acceptability of documents are decided by customs authorities. AI reviews can be wrong. Load plans do not replace the judgment of the people loading the cargo about weight distribution, fragility and securing it. You, or the licensed customs broker acting for you, remain responsible for every declaration, decision and shipment. We are not liable for duties, taxes, penalties, delays or damage that arise from relying on a result without checking it.</p>

<h2>4. Accounts</h2>
<ul><li>Give accurate details and keep them up to date. Each login is for one person; keep your password confidential and tell us at once if you think it has been misused.</li>
<li>Confirm your email address within 24 hours of signing up; until you do, we may pause the account.</li>
<li>Account admins can add and remove users of their organisation and are responsible for what those users do.</li>
<li>You must be at least 18 and use the Service for business or professional purposes.</li></ul>

<h2>5. Beta, plans and fees</h2>
<p>The app is currently in an open beta. During the beta every account is free, with the monthly limits shown on the pricing page and in Account settings, and no payment card is needed. Features may change and the service may be interrupted more often than after launch. When the beta ends we will offer paid plans and tell you by email at least 30 days before any fee would apply to you; you can then choose a plan or keep using the free plan, and your data stays. Paid plans will be billed in advance; prices exclude VAT and other taxes that apply. Paid plans can be cancelled at any time and run until the end of the paid period; fees already paid are not refunded except where the law requires.</p>

<h2>6. Your content</h2>
<p>You keep all rights to the files, documents and data you put in the Service (“Customer Content”). You give us the right to host, copy and process it only to provide, secure and support the Service for you. You confirm that you may share it with us, including any personal data of your own clients, and our <a href="/dpa/">Data Processing Addendum</a> applies to that personal data. You can export or delete your content; when your account closes we delete it as described in the <a href="/privacy/">Privacy Policy</a>.</p>

<h2>7. Acceptable use</h2>
<p>Do not: use the Service unlawfully or to break export-control or sanctions rules; try to get around the daily allowances of the free tools, for example with several accounts or automated requests; copy, scrape or resell the Service or its data; access it with bots except through an interface we provide; probe, scan or test its security without our written permission; upload malware or content you have no right to share; or interfere with other users. We may suspend access that breaks these rules or puts the Service or others at risk, and will tell you why where we can.</p>

<h2>8. Availability and changes</h2>
<p>We work to keep the Service available and accurate, but it is provided as it is and may sometimes be unavailable or contain errors, including in tariff data taken from official sources. We may improve, change or stop features; if we stop a feature of a paid plan we will tell you in advance.</p>

<h2>9. Our intellectual property</h2>
<p>The Service, its software, design and compiled data belong to us or our licensors. You may use them only as part of the Service under these terms.</p>

<h2>10. Liability</h2>
<p>Nothing in these terms limits liability for death or personal injury caused by negligence, for fraud, or any other liability the law does not allow to be limited. Otherwise, we are not liable for loss of profit, revenue, business, goodwill or data, or for any indirect or consequential loss; and our total liability arising from the Service in any 12 months is limited to the greater of the fees you paid us in those 12 months and £100. If you use the Service as a consumer, you keep the rights the law gives you.</p>

<h2>11. Suspension and ending</h2>
<p>You can stop using the Service and ask us to close your account at any time. We may suspend or close an account that seriously or repeatedly breaks these terms, or with 30 days’ notice for any other reason, in which case we refund fees paid for the period after closing. Before closing an account for reasons other than misuse, we give you the chance to export your content.</p>

<h2>12. Changes to these terms</h2>
<p>We may update these terms. We will post the new version here and tell app users by email at least 30 days before material changes take effect. Continuing to use the Service after that means you accept them.</p>

<h2>13. Law and disputes</h2>
<p>These terms are governed by the law of England and Wales, and its courts have jurisdiction. If you are a consumer living elsewhere, you also keep the protection of the mandatory laws of your country and may bring proceedings there.</p>

<h2>14. Contact</h2>
<p>{CONTACT}, or by post to 128 City Road, London, EC1V 2NX, United Kingdom.</p>""")


def cookies():
    return _prose("""
<h2>The app (app.loadandduty.com)</h2>
<p>The app uses one cookie, <code>lad_s</code>, to keep you signed in. It is strictly necessary, set only after you sign in, marked HttpOnly and Secure, and lasts up to 14 days or until you sign out. The app also keeps interface preferences, such as language and list view, in your browser’s local storage. The app has no analytics or advertising cookies.</p>
<h2>The website (loadandduty.com)</h2>
<table><thead><tr><th>Provider</th><th>Purpose</th><th>Type</th></tr></thead><tbody>
<tr><td>Google Analytics</td><td>Counting visits and seeing how pages are used</td><td>Analytics, needs consent in the UK, EEA and Switzerland</td></tr>
<tr><td>Google AdSense</td><td>Showing and measuring ads, which keep the free tools free; may be personalised</td><td>Advertising, needs consent in the UK, EEA and Switzerland</td></tr>
<tr><td>Consent message</td><td>Remembering your cookie choice</td><td>Strictly necessary</td></tr></tbody></table>
<p>In the UK, the EEA and Switzerland no analytics or advertising cookies are set until you accept them in the consent message. You can change your choice at any time from the consent link at the bottom of the page or by clearing cookies in your browser. You can also turn off personalised ads in <a href="https://adssettings.google.com">Google’s Ad Settings</a>.</p>
<p>The free tools on the website send what you type to our app to calculate the answer; they do not set cookies.</p>""")


def dpa():
    return _prose(f"""
<p>This Data Processing Addendum (“DPA”) forms part of the <a href="/terms/">Terms of Service</a> between {COMPANY} (“Processor”) and the organisation using the LoadAndDuty app (“Customer”, the controller). It applies to personal data in Customer Content that we process for the Customer, under Article 28 of the UK GDPR and, where it applies, the EU GDPR.</p>
<h2>1. Subject matter and details</h2>
<ul><li><b>Purpose</b>: providing the app (job files, document storage and checks, classification, landed cost and load plans).</li>
<li><b>Data subjects</b>: the Customer’s users and the people named in the Customer’s documents, such as its clients’, suppliers’ and carriers’ contacts.</li>
<li><b>Types of data</b>: names, business contact details, addresses, signatures and other details in commercial documents. The Customer should not upload special category data.</li>
<li><b>Duration</b>: while the Customer’s account is open, plus the deletion period below.</li></ul>
<h2>2. Our obligations</h2>
<ul><li>We process the data only on the Customer’s documented instructions, which are the terms, this DPA and the Customer’s use of the app, unless the law requires otherwise, in which case we will tell the Customer where allowed.</li>
<li>People who can access the data are bound by confidentiality.</li>
<li>We keep appropriate technical and organisational measures, including encryption in transit, encrypted storage and backups at our hosting provider, salted password hashing, separation of each customer’s data, access limited to staff who need it, and logging of security events.</li>
<li>We help the Customer answer data subjects’ requests and meet its obligations on security, breach notification and impact assessments, taking into account the nature of the processing.</li>
<li>We tell the Customer without undue delay, and in any case within 48 hours, after becoming aware of a personal data breach affecting its data, with the information we have.</li>
<li>When the account closes, we delete the Customer’s personal data within 30 days, unless the Customer asks us to return it first or the law requires us to keep it.</li>
<li>We make available the information needed to show compliance with this DPA and allow reasonable audits, normally by answering written questions, with at least 30 days’ notice and no more than once a year unless a breach or a regulator requires it.</li></ul>
<h2>3. Sub-processors</h2>
<p>The Customer authorises the sub-processors on the <a href="/subprocessors/">sub-processors page</a>. We will give at least 30 days’ notice of a new sub-processor by updating that page and emailing account admins; the Customer may object on reasonable data protection grounds and, if we cannot resolve the objection, close the account and receive a refund of prepaid fees for the remaining period. We impose data protection terms on each sub-processor that are no less protective than this DPA and remain responsible for their performance.</p>
<h2>4. International transfers</h2>
<p>Where processing involves a transfer outside the UK or the EEA, we rely on adequacy regulations or on the UK International Data Transfer Addendum and the EU Standard Contractual Clauses with the recipient.</p>
<h2>5. Precedence</h2>
<p>If this DPA conflicts with the terms on the processing of personal data, this DPA prevails. Contact: {CONTACT}.</p>""")


def subprocessors():
    rows = "".join(f"<tr><td>{n}</td><td>{p}</td><td>{loc}</td><td>{d}</td></tr>" for n, p, loc, d in SUBPROCESSORS)
    return _prose(f"""<p>These are the companies that process personal data for LoadAndDuty. We give at least 30 days’ notice on this page, and by email to app account admins, before adding a new sub-processor that handles Customer Content.</p>
<table><thead><tr><th>Company</th><th>What it does for us</th><th>Where</th><th>Data involved</th></tr></thead><tbody>{rows}</tbody></table>
<p>Exchange rates come from the Central Bank of the Republic of Türkiye and tariff data from official customs sources; no personal data is sent to them.</p>""")


def build(pages, page, intro):
    for url, title, lede, desc, body in [
        ("/privacy/", "Privacy Policy", "What personal data LoadAndDuty collects, why, and your rights.",
         "How LoadAndDuty and the LoadAndDuty app collect, use and protect personal data, and how to use your rights.", privacy()),
        ("/terms/", "Terms of Service", "The rules for using the LoadAndDuty website and app.",
         "Terms of Service for the LoadAndDuty website, free tools and app: accounts, the beta and plans, your content, acceptable use and liability.", terms()),
        ("/cookies/", "Cookie Policy", "The cookies the website and the app use, and how to control them.",
         "Which cookies the LoadAndDuty website and app use and how to change your choice.", cookies()),
        ("/dpa/", "Data Processing Addendum", "How we process personal data in the documents and files business customers put in the app.",
         "LoadAndDuty Data Processing Addendum under UK and EU GDPR Article 28 for business customers of the app.", dpa()),
        ("/subprocessors/", "Sub-processors", "The companies that process personal data for LoadAndDuty.",
         "List of sub-processors used by LoadAndDuty, what they do and where they process data.", subprocessors()),
    ]:
        body_html = intro(title, lede, [("/", "LoadAndDuty"), (url, title)]) + body
        pages[url] = page(url, f"{title} | LoadAndDuty", desc, body_html, url)

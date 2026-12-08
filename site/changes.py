"""Tariff change tracker: /tariff-changes/ (all markets) and /tariff-changes/<market>/ (archive), plus an RSS feed.

Built from data/<m>-tariff/changes.json, which each pipeline appends to when the official source changes, and from
data/status.json (last check of every feed, written in the site build by pipelines/tariff_status.py).
Entries marked "method" come from a change in how we read a source, not from the tariff, and are not shown.
A market page exists only once a real change has been recorded; until then the hub shows the monitoring status.
"""
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta
from html import escape as e
from pathlib import Path

NAMES = {"tr": "Türkiye", "eu": "European Union", "uk": "United Kingdom", "ca": "Canada", "jp": "Japan",
         "kr": "South Korea", "cn": "China", "vn": "Vietnam", "mx": "Mexico", "br": "Brazil",
         "gcc": "Gulf Cooperation Council (GCC)", "za": "Southern African Customs Union (SACU)", "nz": "New Zealand",
         "no": "Norway", "lk": "Sri Lanka", "ch": "Switzerland", "ua": "Ukraine", "eac": "East African Community (EAC)", "my": "Malaysia"}
SLUG = {"tr": "turkiye", "eu": "european-union", "uk": "united-kingdom", "ca": "canada", "jp": "japan",
        "kr": "south-korea", "cn": "china", "vn": "vietnam", "mx": "mexico", "br": "brazil", "gcc": "gcc",
        "za": "south-africa-sacu", "nz": "new-zealand", "no": "norway", "lk": "sri-lanka", "ch": "switzerland", "ua": "ukraine", "eac": "east-african-community", "my": "malaysia"}
KIND = {"rate": "Rate changed", "added": "New line", "removed": "Line removed", "description": "Wording changed"}


def load(data_dir):
    logs = {}
    for k in NAMES:
        f = Path(data_dir) / f"{k}-tariff" / "changes.json"
        if f.exists():
            logs[k] = [x for x in json.loads(f.read_text(encoding="utf-8")) if not x.get("method")]
    st = Path(data_dir) / "status.json"
    status = json.loads(st.read_text(encoding="utf-8")) if st.exists() else {"markets": []}
    return logs, status


def show_rate(v):
    if isinstance(v, dict):
        return "; ".join(f"{k} {x}" for k, x in v.items() if x not in (None, ""))
    if isinstance(v, (int, float)):
        return f"{v:g}%"
    return str(v if v not in (None, "") else "–")


def _num(v):
    if isinstance(v, dict):
        v = v.get("duty") or v.get("general") or v.get("du")
    m = re.match(r"^\s*(\d+(?:[.,]\d+)?)\s*%?\s*$", str(v if v is not None else "")) if v not in (None, "") else None
    if m:
        return float(m.group(1).replace(",", "."))
    return 0.0 if str(v).strip().lower() == "free" else None


def direction(c):
    if c.get("kind") != "rate":
        return ""
    a, b = _num(c.get("old")), _num(c.get("new"))
    if a is None or b is None or a == b:
        return "changed"
    return "up" if b > a else "down"


def hts_link(code):
    d = re.sub(r"\D", "", code)
    return f"/hts/{d[:4]}/" if len(d) >= 4 else ""


def table(key, changes, limit=400):
    rows = ""
    for c in changes[:limit]:
        arrow = {"up": " ▲", "down": " ▼"}.get(direction(c), "")
        link = hts_link(c["code"])
        code = f'<a href="{link}">{e(c["code"])}</a>' if link else e(c["code"])
        old = show_rate(c.get("old")) if c["kind"] in ("rate", "removed") else ""
        new = show_rate(c.get("new")) if c["kind"] in ("rate", "added") else ""
        desc = c.get("desc") if c["kind"] != "description" else f'{c.get("old", "")} → {c.get("new", "")}'
        rows += (f'<tr><td class="c">{code}</td><td>{e(str(desc or "")[:160])}</td><td>{e(KIND.get(c["kind"], c["kind"]))}</td>'
                 f'<td class="num">{e(old)}</td><td class="num">{e(new)}{arrow}</td></tr>')
    more = f'<p class="note">{len(changes) - limit} more lines changed in this update.</p>' if len(changes) > limit else ""
    return (f'<div class="tablewrap"><table class="hts"><thead><tr><th>Code</th><th>Goods</th><th>Change</th>'
            f'<th class="num">Before</th><th class="num">Now</th></tr></thead><tbody>{rows}</tbody></table></div>{more}')


def counts(changes):
    c = Counter(x["kind"] for x in changes)
    d = Counter(direction(x) for x in changes if x["kind"] == "rate")
    parts = []
    if d["up"]:
        parts.append(f'{d["up"]} rate increase{"s" if d["up"] != 1 else ""}')
    if d["down"]:
        parts.append(f'{d["down"]} rate cut{"s" if d["down"] != 1 else ""}')
    other = c["rate"] - d["up"] - d["down"]
    if other:
        parts.append(f"{other} other rate change{'s' if other != 1 else ''}")
    for k, label in (("added", "new lines"), ("removed", "lines removed"), ("description", "wording changes")):
        if c[k]:
            parts.append(f"{c[k]} {label}")
    return ", ".join(parts)


def status_table(status):
    rows = ""
    for m in status.get("markets", []):
        k = m["key"]
        checked = (m.get("last_ok") or "")[:10] or "–"
        state = "Behind schedule" if m.get("stale") else ("Partly from the previous read" if m.get("carried_over") else "Up to date")
        name = NAMES.get(k, m.get("name", k))
        src = f'<a href="{e(m["source"])}" rel="noopener">official source</a>' if m.get("source") else ""
        rows += (f'<tr><td>{e(name)}</td><td class="num">{m.get("lines", 0):,}</td><td>{e(checked)}</td>'
                 f'<td>{e(m.get("data_changed") or "–")}</td><td>{state}</td><td>{src}</td></tr>')
    return (f'<div class="tablewrap"><table><thead><tr><th>Market</th><th class="num">Tariff lines</th><th>Last checked</th>'
            f'<th>Data last changed</th><th>Status</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table></div>')


def build(pages, page, intro, data_dir, site):
    logs, status = load(data_dir)
    since = date.today() - timedelta(days=84)
    recent = []
    for k, log in logs.items():
        for entry in log:
            if entry["date"] >= since.isoformat():
                recent.append((entry["date"], k, entry))
    recent.sort(key=lambda x: (x[0], x[1]), reverse=True)
    idx = "/tariff-changes/"
    crumbs = [("/", "LoadAndDuty"), (idx, "Tariff changes")]
    n = len(status.get("markets", [])) or 19
    body = intro(f"Import tariff changes in {n} markets",
                 "We re-read the official tariff of each market below on a fixed schedule (weekly for most, monthly where the tariff "
                 "is published once a year) and record what changed: rate increases and cuts, new and removed tariff lines.", crumbs)
    if recent:
        latest = ""
        for d, k, entry in recent[:12]:
            ch = entry["changes"]
            latest += (f'<h3>{e(NAMES[k])}: {e(d)}</h3><p>{e(counts(ch))}. <a href="{idx}{SLUG[k]}/">All {e(NAMES[k])} changes</a></p>'
                       + table(k, [c for c in ch if c["kind"] == "rate"][:25] or ch[:25], 25))
        body += f'<section><div class="wrap prose"><h2>Latest changes</h2>{latest}</div></section>'
    else:
        body += ('<section><div class="wrap prose"><h2>Latest changes</h2><p>Monitoring started on 7 December 2026. '
                 'No tariff changes have been recorded since then; each market is listed below with its last check.</p></div></section>')
    body += f"""<section style="padding-top:0"><div class="wrap prose"><h2>What we monitor</h2>
{status_table(status)}
<p class="note">Last checked: the last successful read of the official source. Data last changed: the last time the published tariff differed from the previous read. Rates shown are each market's general (non-preferential) duty; preferential rates, VAT and trade remedies are not tracked here. Changes in how we read a source are not listed as tariff changes. Status generated {e(status.get("generated", "")[:16].replace("T", " "))} UTC.</p>
<p><a href="{idx}feed.xml">RSS feed of tariff changes</a> · <a href="/hts-code-lookup/">HTS codes and duty in 10 markets</a></p></div></section>"""
    pages[idx] = page(idx, f"Import tariff changes in {n} markets | LoadAndDuty",
                      "Record of import duty rate increases, cuts and new tariff lines in the EU, UK, Canada, Japan, China, Mexico, Brazil, the GCC and more, from official customs files.", body, idx)
    items = []
    for k, log in logs.items():
        if not log:
            continue
        u = f"{idx}{SLUG[k]}/"
        secs = "".join(f'<h2>{e(entry["date"])}</h2><p>{e(counts(entry["changes"]))}.</p>' + table(k, entry["changes"])
                       for entry in reversed(log))
        b = intro(f"{NAMES[k]} import tariff changes",
                  f"Changes to {e(NAMES[k])}'s published import tariff, as recorded from the official source on each scheduled check.", crumbs + [(u, NAMES[k])])
        b += f'<section><div class="wrap prose">{secs}<p><a href="{idx}">All markets</a></p></div></section>'
        pages[u] = page(u, f"{NAMES[k]} import tariff changes | LoadAndDuty",
                        f"Recorded changes to {NAMES[k]}'s import duty rates and tariff lines, from the official tariff.", b, idx)
        for entry in log[-20:]:
            items.append((entry["date"], k, entry))
    items.sort(key=lambda x: x[0], reverse=True)
    rss = "".join(f"<item><title>{e(NAMES[k])}: {e(counts(en['changes']))}</title><link>{site}{idx}{SLUG[k]}/</link>"
                  f"<guid isPermaLink=\"false\">{k}-{e(d)}-{len(en['changes'])}</guid><pubDate>{datetime.strptime(d, '%Y-%m-%d').strftime('%a, %d %b %Y 00:00:00 GMT')}</pubDate></item>" for d, k, en in items[:50])
    feed = (f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>LoadAndDuty tariff changes</title>'
            f"<link>{site}{idx}</link><description>Import tariff changes recorded from official customs sources.</description>{rss}</channel></rss>")
    return feed

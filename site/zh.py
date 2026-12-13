"""Simplified Chinese section: /zh/, /zh/hts/ and /zh/hts/<heading>/.

For exporters in China: each U.S. HTS heading with the Chinese tariff wording for the same 6-digit
subheadings (from the Customs Tariff of the PRC, data/cn-tariff) next to the U.S. general rate, a flag
where the U.S. schedule points to Chapter 99 additional duties, and China's own MFN rate.
Pages are built from the English page template and localized (lang, menu, footer, hreflang).
"""
import re
from html import escape as e

import hts as hts_mod

ZH_NAV = [("/zh/hts/", "美国HTS编码与关税"), ("/import-duty-calculator/", "关税计算器（英文）"), ("/guides/", "指南（英文）")]

CHROME = [
    ('<html lang="en">', '<html lang="zh-Hans">'),
    (">Skip to content<", ">跳到正文<"),
    ("Freight, trucking and import calculators built on published rules and official data. Estimates only: the carrier, tax authority or customs makes the final call.",
     "基于官方公布规则与数据的货运与进口计算工具。结果仅供参考，最终以承运人、税务机关或海关的决定为准。"),
    ("<b>Tools</b>", "<b>工具</b>"), ("<b>About</b>", "<b>关于</b>"),
    (">About and sources<", ">关于与数据来源<"), (">Privacy<", ">隐私<"), (">Editorial policy<", ">编辑方针<"), (">Contact<", ">联系<"),
    ("LoadAndDuty is operated by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821). Registered office: 128 City Road, London, EC1V 2NX, United Kingdom.",
     "LoadAndDuty 由 ZAL Enterprise Ltd 运营，该公司在英格兰及威尔士注册（公司编号 17616821），注册地址：128 City Road, London, EC1V 2NX, United Kingdom。"),
]


def localize(html, en_path):
    for a, b in CHROME:
        html = html.replace(a, b)
    nav = "".join(f'<a href="{u}">{e(t)}</a>' for u, t in ZH_NAV)
    html = re.sub(r'(<nav class="nav" aria-label=")Main(">).*?(</nav>)', lambda m: f"{m.group(1)}主菜单{m.group(2)}{nav}{m.group(3)}", html, flags=re.S)
    return html


def hreflang(en_path, zh_path, site):
    return (f'<link rel="alternate" hreflang="en" href="{site}{en_path}">'
            f'<link rel="alternate" hreflang="zh-Hans" href="{site}{zh_path}">'
            f'<link rel="alternate" hreflang="x-default" href="{site}{en_path}">\n')


def _cn_by_hs6(cn, heading):
    h = (cn or {}).get("headings", {}).get(heading)
    out = {}
    if not h:
        return out
    for ln in h["lines"]:
        d = ln["code"].replace(".", "")
        out.setdefault(d[:6], []).append(ln)
    return out


def _zh_desc(lines):
    """Chinese wording for a 6-digit subheading: the shared parent text, or the line texts."""
    if not lines:
        return ""
    if len(lines) == 1:
        ln = lines[0]
        return "：".join([p for p in ln["path"][-1:]] + [ln["desc"]]) if ln["desc"] in ("其他",) and ln["path"] else ln["desc"]
    parents = [ln["path"][-1] for ln in lines if ln["path"]]
    if parents and len(set(parents)) == 1:
        return parents[0] + "（" + "、".join(dict.fromkeys(ln["desc"] for ln in lines if ln["desc"] != "其他")) + "等）"
    return "；".join(dict.fromkeys(ln["desc"] for ln in lines))[:120]


def _rate(v):
    v = (v or "").strip()
    return "免税" if v in ("Free", "0") else v


def build(pages, page, intro, src, cn, site):
    if not cn:
        return 0
    meta, chapters = hts_mod.load(src)
    if not meta:
        return 0
    made = []
    index_items = []
    for ch, rows in chapters.items():
        for head_row, lines in hts_mod.headings(rows):
            h = head_row[0][:4]
            cnh = cn["headings"].get(h)
            if not cnh:
                continue
            cn6 = _cn_by_hs6(cn, h)
            us6 = {}
            for r in [head_row] + lines:
                d = r[0].replace(".", "")
                if len(d) >= 8 and r[3]:
                    us6.setdefault(d[:6], []).append(r)
            if not us6:
                continue
            trs = ""
            for s6 in sorted(us6):
                rs = us6[s6]
                rates = list(dict.fromkeys(_rate(r[3]) for r in rs))
                codes = [r[0] for r in rs if len(r[0].replace(".", "")) == 10] or [rs[0][0]]
                cnl = cn6.get(s6, [])
                cn_rate = "、".join(dict.fromkeys(f"{ln['duty']}%" if re.fullmatch(r"[\d.]+", ln.get("duty") or "") else (ln.get("duty") or "–") for ln in cnl)) or "–"
                trs += (f'<tr><td class="c">{s6[:4]}.{s6[4:]}</td><td>{e(_zh_desc(cnl)) or "–"}</td>'
                        f'<td class="c">{e(", ".join(codes[:3]))}{" 等" if len(codes) > 3 else ""}</td>'
                        f'<td class="r">{e(" / ".join(rates))}</td>'
                        f'<td class="r">{e(cn_rate)}</td></tr>')
            u = f"/zh/hts/{h}/"
            en = f"/hts/{h}/"
            title_zh = cnh["desc"] or h
            crumbs = [("/zh/", "LoadAndDuty 中文"), ("/zh/hts/", "美国HTS编码"), (u, h)]
            body = intro(f"{h} {title_zh}：美国进口关税（HTS）",
                         f"出口到美国的{e(title_zh)}适用哪些美国HTS编码和关税税率。美国协调关税表（HTS）与中国税则的前6位相同，下表按6位子目对照。", crumbs)
            body += f"""<section><div class="wrap">
<div class="tablewrap"><table class="hts"><thead><tr><th>子目</th><th>中国税则货品名称</th><th>美国HTS编码</th><th>美国一般税率</th><th>中国最惠国税率</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note" style="margin-top:10px">美国一般税率（General）适用于与美国有正常贸易关系的国家。原产于中国的货物除一般税率外，还可能需要缴纳第99章规定的附加关税（例如301条款关税及其他行政令关税），税率随政策调整而变化。美国编码的第7位以后为美国本国子目，请以英文版页面和美国海关（CBP）的规定为准。中国最惠国税率含暂定税率，用于从美国以外国家进口到中国的参考。</p>
<p><a href="{en}" hreflang="en">English: HTS {h} duty rates and all 10-digit lines</a> · <a href="/zh/hts/">全部章节</a></p>
<p class="note">数据来源：美国国际贸易委员会（USITC）协调关税表；国务院关税税则委员会《中华人民共和国进出口税则（{e(cn.get("edition", ""))}）》。仅供参考，不构成法律或报关意见；最终归类由报关行或海关确定。</p>
</div></section>"""
            short = title_zh
            if len(short) > 44:  # Chinese has no spaces to cut at: stop at the last list comma that fits
                cut = max(short.rfind(x, 0, 44) for x in "、，；,;")
                short = (short[:cut] if cut >= 8 else short[:43]) + "等"
            html = page(u, f"HTS {h} {short} 美国进口关税税率 | LoadAndDuty", f"{title_zh}（HTS {h}）出口美国的关税税率与美国HTS编码，按6位子目与中国税则对照，并说明原产于中国商品的附加关税。", body, "/zh/hts/")
            html = localize(html, en).replace('<link rel="icon"', hreflang(en, u, site) + '<link rel="icon"', 1)
            pages[u] = html
            made.append((h, title_zh, ch))
            if en in pages:
                pages[en] = pages[en].replace('<link rel="icon"', hreflang(en, u, site) + '<link rel="icon"', 1)
    # index
    by_ch = {}
    for h, t, ch in made:
        by_ch.setdefault(ch, []).append((h, t))
    secs = "".join(f'<h2>第{int(ch)}章</h2><ul>' + "".join(f'<li><a href="/zh/hts/{h}/"><b>{h}</b> {e(t)}</a></li>' for h, t in items) + "</ul>"
                   for ch, items in sorted(by_ch.items()))
    u = "/zh/hts/"
    body = intro("美国HTS编码与进口关税（中文）", f"按章节查找出口美国商品的HTS编码与关税税率，共 {len(made)} 个税目，与中国税则6位子目对照。", [("/zh/", "LoadAndDuty 中文"), (u, "美国HTS编码")])
    body += f'<section><div class="wrap prose">{secs}<p><a href="/hts-code-lookup/" hreflang="en">English: HTS code lookup</a></p></div></section>'
    pages[u] = localize(page(u, "美国HTS编码查询与进口关税税率（中文） | LoadAndDuty", "出口美国商品的HTS编码和美国进口关税税率，按章节浏览，与中国税则对照。", body, u), "/hts-code-lookup/") \
        .replace('<link rel="icon"', hreflang("/hts-code-lookup/", u, site) + '<link rel="icon"', 1)
    if "/hts-code-lookup/" in pages:
        pages["/hts-code-lookup/"] = pages["/hts-code-lookup/"].replace('<link rel="icon"', hreflang("/hts-code-lookup/", u, site) + '<link rel="icon"', 1)
    # home
    u = "/zh/"
    body = intro("LoadAndDuty 中文", "面向中国出口企业的美国进口关税资料：HTS编码、美国一般税率，以及与中国税则的对照。", [(u, "LoadAndDuty 中文")])
    body += f"""<section><div class="wrap prose">
<p><a class="btn" href="/zh/hts/">按章节查找美国HTS编码与关税</a></p>
<h2>使用说明</h2>
<ul><li>美国HTS编码共10位，前6位为国际通用的协调制度（HS）编码，与中国税则前6位一致。</li>
<li>美国一般税率之外，原产于中国的商品可能需要缴纳第99章的附加关税，请在申报前与美国报关行确认。</li>
<li>关税计算器和完整的英文资料见 <a href="/" hreflang="en">英文版首页</a>。</li></ul>
</div></section>"""
    pages[u] = localize(page(u, "LoadAndDuty 中文：美国进口关税与HTS编码", "面向中国出口企业的美国进口关税资料：HTS编码、美国税率与附加关税提示。", body, u), "/") \
        .replace('<link rel="icon"', hreflang("/", u, site) + '<link rel="icon"', 1)
    if "/" in pages:
        pages["/"] = pages["/"].replace('<link rel="icon"', hreflang("/", u, site) + '<link rel="icon"', 1)
    return len(made)

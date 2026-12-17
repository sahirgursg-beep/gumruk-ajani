"""Spanish section: /es/, /es/hts/ and /es/hts/<heading>/.

For exporters in Mexico and Latin America: each U.S. HTS heading with the Spanish wording for the same
6-digit subheadings (from Mexico's LIGIE, data/mx-tariff) next to the U.S. general rate and Mexico's own
general import duty (IGI). Pages are built from the English page template and localized (lang, menu,
footer). hreflang links tie the English, Chinese and Spanish versions of a page together.
"""
import re
from html import escape as e

import hts as hts_mod

ES_NAV = [("/es/hts/", "Códigos HTS y aranceles de EE. UU."), ("/import-duty-calculator/", "Calculadora (inglés)"), ("/guides/", "Guías (inglés)")]

CHROME = [
    ('<html lang="en">', '<html lang="es">'),
    (">Skip to content<", ">Ir al contenido<"),
    ("Freight, trucking and import calculators built on published rules and official data. Estimates only: the carrier, tax authority or customs makes the final call.",
     "Calculadoras de flete, autotransporte e importación basadas en reglas y datos oficiales publicados. Solo estimaciones: la decisión final corresponde al transportista, a la autoridad fiscal o a la aduana."),
    ("<b>Tools</b>", "<b>Herramientas</b>"), ("<b>About</b>", "<b>Acerca de</b>"),
    (">About and sources<", ">Acerca de y fuentes<"), (">Privacy<", ">Privacidad<"), (">Editorial policy<", ">Política editorial<"), (">Contact<", ">Contacto<"),
    ("LoadAndDuty is operated by ZAL Enterprise Ltd, a company registered in England and Wales (company number 17616821). Registered office: 128 City Road, London, EC1V 2NX, United Kingdom.",
     "LoadAndDuty es operado por ZAL Enterprise Ltd, sociedad registrada en Inglaterra y Gales (número 17616821). Domicilio social: 128 City Road, London, EC1V 2NX, Reino Unido."),
]

GENERIC = ("Los demás", "Las demás", "Otros", "Otras")


def localize(html):
    for a, b in CHROME:
        html = html.replace(a, b)
    nav = "".join(f'<a href="{u}">{e(t)}</a>' for u, t in ES_NAV)
    return re.sub(r'(<nav class="nav" aria-label=")Main(">).*?(</nav>)', lambda m: f"{m.group(1)}Menú principal{m.group(2)}{nav}{m.group(3)}", html, flags=re.S)


def link_versions(pages, versions, site):
    """versions: [(hreflang, path)], English first. Each page that exists gets the full set once."""
    live = [(lang, p) for lang, p in versions if p in pages and 'name="robots" content="noindex' not in pages[p]]  # no alternates to pages kept out of the index
    if len(live) < 2:
        return
    block = "".join(f'<link rel="alternate" hreflang="{lang}" href="{site}{p}">' for lang, p in live)
    block += f'<link rel="alternate" hreflang="x-default" href="{site}{live[0][1]}">\n'
    for _, p in live:
        html = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]*">\n?', "", pages[p])
        pages[p] = html.replace('<link rel="icon"', block + '<link rel="icon"', 1)


def _mx_by_hs6(mx, heading):
    h = (mx or {}).get("headings", {}).get(heading)
    out = {}
    for ln in (h or {}).get("lines", []):
        out.setdefault(ln["code"].replace(".", "")[:6], []).append(ln)
    return out


def _es_desc(lines):
    """Spanish wording for a 6-digit subheading: the subheading text the lines share, or the line texts."""
    if not lines:
        return ""
    parents = [ln["path"][-1] for ln in lines if ln["path"]]
    if len(lines) == 1:
        ln = lines[0]
        if ln["desc"] in GENERIC and parents:
            return parents[0] if parents[0] not in GENERIC else ": ".join(ln["path"][-2:])
        return ln["desc"]
    if parents and len(set(parents)) == 1 and parents[0] not in GENERIC:
        return parents[0]
    return "; ".join(dict.fromkeys(ln["desc"] for ln in lines if ln["desc"] not in GENERIC))[:160]


def _rate(v):
    v = (v or "").strip()
    return "Libre" if v in ("Free", "0") else v


def _igi(lines):
    vals = []
    for ln in lines:
        d = ln.get("duty") or ""
        v = "Ex." if d == "0" else (f"{d}%" if d else (ln.get("igi") or "–"))
        if v not in vals:
            vals.append(v)
    return ", ".join(vals) or "–"


def build(pages, page, intro, src, mx, site):
    if not mx:
        return 0
    meta, chapters = hts_mod.load(src)
    if not meta:
        return 0
    made = []
    for ch, rows in chapters.items():
        for head_row, lines in hts_mod.headings(rows):
            h = head_row[0][:4]
            mxh = mx["headings"].get(h)
            if not mxh:
                continue
            mx6 = _mx_by_hs6(mx, h)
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
                ml = mx6.get(s6, [])
                trs += (f'<tr><td class="c">{s6[:4]}.{s6[4:]}</td><td>{e(_es_desc(ml)) or "–"}</td>'
                        f'<td class="c">{e(", ".join(codes[:3]))}{" y otras" if len(codes) > 3 else ""}</td>'
                        f'<td class="r">{e(" / ".join(rates))}</td>'
                        f'<td class="r">{e(_igi(ml))}</td></tr>')
            u, en = f"/es/hts/{h}/", f"/hts/{h}/"
            title = mxh["desc"] or h
            crumbs = [("/es/", "LoadAndDuty en español"), ("/es/hts/", "Códigos HTS"), (u, h)]
            body = intro(f"{h} {title}: arancel de importación de EE. UU. (HTS)",
                         f"Qué códigos HTS y qué aranceles aplica Estados Unidos a {e(title[:1].lower() + title[1:])}. "
                         "Los primeros 6 dígitos del HTS de EE. UU. coinciden con la tarifa mexicana (LIGIE); la tabla compara cada subpartida.", crumbs)
            body += f"""<section><div class="wrap">
<div class="tablewrap"><table class="hts"><thead><tr><th>Subpartida</th><th>Descripción (LIGIE, México)</th><th>Códigos HTS de EE. UU.</th><th>Arancel general EE. UU.</th><th>IGI México</th></tr></thead><tbody>{trs}</tbody></table></div>
<p class="note" style="margin-top:10px">El arancel general (General) de EE. UU. se aplica a los países con relaciones comerciales normales. Las mercancías que califican como originarias bajo el T-MEC (USMCA) pueden entrar con arancel preferencial; las que no califican pueden pagar además derechos adicionales del capítulo 99, que cambian con la política comercial. Los dígitos 7 a 10 del código son subdivisiones propias de EE. UU.: confirme con la versión en inglés y con CBP. El IGI de México es el impuesto general de importación para orígenes sin tratado comercial con México; «Ex.» significa exento.</p>
<p><a href="{en}" hreflang="en">English: HTS {h} duty rates and all 10-digit lines</a> · <a href="/es/hts/">Todos los capítulos</a></p>
<p class="note">Fuentes: Comisión de Comercio Internacional de EE. UU. (USITC), Harmonized Tariff Schedule; Ley de los Impuestos Generales de Importación y de Exportación (LIGIE), texto vigente publicado por la Cámara de Diputados (última reforma DOF {e(mx.get("reform", ""))}). Solo con fines informativos; no es asesoría legal ni aduanal. La clasificación final la determina su agente aduanal o la aduana.</p>
</div></section>"""
            pages[u] = localize(page(u, f"HTS {h} {title}: arancel de importación de EE. UU. | LoadAndDuty",
                                     f"Partida {h}: aranceles de EE. UU. y códigos HTS para {title[:1].lower() + title[1:]}, comparados con la tarifa mexicana (LIGIE) por subpartida.", body, "/es/hts/"))
            made.append((h, title, ch))
            link_versions(pages, [("en", en), ("zh-Hans", f"/zh/hts/{h}/"), ("es", u)], site)
    by_ch = {}
    for h, t, ch in made:
        by_ch.setdefault(ch, []).append((h, t))
    secs = "".join(f"<h2>Capítulo {int(ch)}</h2><ul>" + "".join(f'<li><a href="/es/hts/{h}/"><b>{h}</b> {e(t)}</a></li>' for h, t in items) + "</ul>"
                   for ch, items in sorted(by_ch.items()))
    u = "/es/hts/"
    body = intro("Códigos HTS y aranceles de importación de EE. UU. (en español)",
                 f"Busque por capítulo el código HTS y el arancel de EE. UU. de su producto: {len(made)} partidas, comparadas con la tarifa mexicana (LIGIE) a 6 dígitos.",
                 [("/es/", "LoadAndDuty en español"), (u, "Códigos HTS")])
    body += f'<section><div class="wrap prose">{secs}<p><a href="/hts-code-lookup/" hreflang="en">English: HTS code lookup</a></p></div></section>'
    pages[u] = localize(page(u, "Códigos HTS y aranceles de importación de EE. UU. en español | LoadAndDuty",
                             "Códigos HTS y aranceles de importación de Estados Unidos por capítulo, comparados con la tarifa mexicana (LIGIE).", body, u))
    link_versions(pages, [("en", "/hts-code-lookup/"), ("zh-Hans", "/zh/hts/"), ("es", u)], site)
    u = "/es/"
    body = intro("LoadAndDuty en español", "Aranceles de importación de Estados Unidos para exportadores de México y América Latina: códigos HTS, arancel general y comparación con la LIGIE.", [(u, "LoadAndDuty en español")])
    body += """<section><div class="wrap prose">
<p><a class="btn" href="/es/hts/">Buscar códigos HTS y aranceles por capítulo</a></p>
<h2>Cómo usar estas páginas</h2>
<ul><li>El código HTS de EE. UU. tiene 10 dígitos; los primeros 6 son el Sistema Armonizado (SA), los mismos que en la fracción arancelaria mexicana.</li>
<li>Si su mercancía califica como originaria bajo el T-MEC (USMCA), puede entrar a EE. UU. con arancel preferencial. Confirme las reglas de origen y los derechos adicionales vigentes con su agente aduanal antes de exportar.</li>
<li>La calculadora de aranceles y el resto del contenido están en la <a href="/" hreflang="en">versión en inglés</a>.</li></ul>
</div></section>"""
    pages[u] = localize(page(u, "LoadAndDuty en español: aranceles de importación de EE. UU. y códigos HTS",
                             "Aranceles de importación de EE. UU. para exportadores de México y América Latina: códigos HTS y comparación con la LIGIE.", body, u))
    link_versions(pages, [("en", "/"), ("zh-Hans", "/zh/"), ("es", u)], site)
    return len(made)

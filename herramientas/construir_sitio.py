"""Genera sitio_v2/index.html a partir de contenido.py y de las imágenes en sitio_v2/media.
Uso:  python construir_sitio.py <carpeta_sitio>
"""
import sys, json, re, pathlib, html
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import T, BRANDS, DISCIPLINES, TYPES, TITLES, FEATURED, BRAND_STRIP, EMAIL, WHATSAPP, WHATSAPP_TXT, SITE_URL

OUT = pathlib.Path(sys.argv[1])
SIZES = json.loads((OUT / "media" / "sizes.json").read_text())
esc = html.escape

# ------------------------------------------------------------------ piezas
def classify(k):
    brand = "ongo" if "ongo" in k else ("an" if k.startswith("an_") else "porto")
    if k.startswith("banner_") and k != "banner_porto":
        t = "email" if "email" in k else ("mobile" if "mobile" in k else "web")
        tkey = k if "email" in k else re.sub(r"_(web|mobile)", "", k)
        return brand, "web", t, tkey
    if "_ig_" in k:
        t = "reel" if "reels" in k else ("story" if "stories" in k else "post")
        return brand, "redes", t, k
    if k.startswith(("caja_", "banda_", "bolsa_", "ongo_packaging")):
        return brand, "packaging", "pack", k
    if k in ("banner_porto", "material_pop"):
        return brand, "merch", "pop", k
    if k.startswith("merch_"):
        return brand, "merch", "merch", k
    return brand, "indumentaria", "wear", k

def natkey(s):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)]

pieces = []
for k in SIZES:
    if k in ("julieta_foto", "foto_perfil_linkedin"):
        continue
    brand, disc, typ, tkey = classify(k)
    if typ == "reel":
        n = re.search(r"(\d+)$", k).group(1)
        title = (f"Reel #{n}", f"Reel #{n}")
    else:
        title = TITLES.get(tkey) or TITLES.get(k) or (k, k)
    w, h = SIZES[k]
    pieces.append({"id": k, "b": brand, "d": disc, "t": typ, "es": title[0], "en": title[1],
                   "w": w, "h": h, "v": typ == "reel"})

disc_order = list(DISCIPLINES)
type_order = ["web", "mobile", "email", "post", "story", "reel", "pack", "wear", "merch", "pop"]
pieces.sort(key=lambda p: (FEATURED.index(p["id"]) if p["id"] in FEATURED else 999,
                           disc_order.index(p["d"]), type_order.index(p["t"]), natkey(p["id"])))
for p in pieces:
    p["f"] = p["id"] in FEATURED
COUNT = len(pieces)
brand_counts = {b: sum(1 for p in pieces if p["b"] == b) for b in BRANDS}

# ------------------------------------------------------------------ helpers
def img(k, cls="", alt="", sizes="(max-width: 700px) 50vw, 360px", eager=False):
    w, h = SIZES.get(k, (800, 800))
    return (f'<img class="{cls}" src="media/thumb/{k}.webp" alt="{esc(alt)}" width="{w}" height="{h}"'
            f'{"" if eager else " loading=\"lazy\""} decoding="async">')

def head(label, title, intro=None, light=False):
    s = f'<div class="sec-head{" sec-head--light" if light else ""}"><p class="eyebrow">{label}</p><h2 class="h2">{title}</h2>'
    if intro:
        s += f'<p class="lead">{intro}</p>'
    return s + "</div>"

def mosaic(keys, name):
    a, b, c = keys
    return (f'<div class="mosaic">{img(a, "m1", name)}{img(b, "m2", "")}{img(c, "m3", "")}</div>')

ARROW = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h11m-4-5 5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICON_MAIL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6.5A1.5 1.5 0 0 1 4.5 5h15A1.5 1.5 0 0 1 21 6.5v11a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5zm1.6.2 7.4 5.6 7.4-5.6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>'
ICON_WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.2a8.7 8.7 0 0 0-7.5 13.1L3.3 20.7l4.5-1.2A8.7 8.7 0 1 0 12 3.2Zm0 1.6a7.1 7.1 0 1 1-3.7 13.2l-.3-.2-2.4.6.7-2.3-.2-.3A7.1 7.1 0 0 1 12 4.8Zm-2.6 3.6c-.2 0-.5 0-.7.3-.3.3-.9.9-.9 2.1s.9 2.4 1 2.6c.1.2 1.8 2.9 4.5 3.9 2.2.9 2.7.7 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.5-.3-1.7-.8c-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6 6 0 0 1-3-2.6c-.2-.4.2-.4.6-1.2.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.5-.4Z" fill="currentColor"/></svg>'
ICON_DL = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3v10m-4-4 4 4 4-4M4 16h12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'

MAILTO = f"mailto:{EMAIL}"
WA = f"https://wa.me/{WHATSAPP}"

# ------------------------------------------------------------------ CV
def render_cv(L):
    t = T[L]
    o = [f'<main class="panel cv" id="cv-{L}" data-tab="cv" data-lang="{L}" lang="{L}" hidden>']

    # HERO
    areas = "".join(f"<li>{a}</li>" for a in t["hero_areas"])
    o.append(f'''
<section class="hero" id="cv-{L}-inicio">
  <div class="hero-bg" aria-hidden="true"><span class="blob b1"></span><span class="blob b2"></span><span class="blob b3"></span></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="status"><span class="dot"></span>{t["hero_status"]}</p>
      <h1 class="hero-name">Julieta <em>Gadea</em></h1>
      <p class="hero-role">{t["hero_role"]}</p>
      <p class="hero-lead">{t["hero_lead"]}</p>
      <ul class="hero-areas">{areas}</ul>
      <div class="actions">
        <a class="btn btn-primary" href="#portfolio{'-en' if L == 'en' else ''}">{t["btn_portfolio"]} {ARROW}</a>
        <button class="btn btn-ghost js-print" type="button">{ICON_DL} {t["btn_cv"]}</button>
      </div>
    </div>
    <div class="hero-photo">
      <div class="arch"><img src="media/full/foto_perfil.webp" alt="Julieta Gadea" width="900" height="900" fetchpriority="high"></div>
      <div class="sticker sticker-years"><strong>+4</strong><span>{t["badge_years"]}</span></div>
      <div class="sticker sticker-star" aria-hidden="true">✦</div>
    </div>
  </div>
</section>''')

    # MARCAS
    strip = "".join(f'<li>{b}</li>' for b in BRAND_STRIP)
    o.append(f'<section class="brands-strip" aria-label="{t["brands_label"]}"><div class="wrap"><p class="eyebrow eyebrow--center">{t["brands_label"]}</p><ul>{strip}</ul></div></section>')

    # SOBRE MÍ
    paras = "".join(f"<p>{p}</p>" for p in t["about_text"])
    stats = "".join(f'<div class="stat"><strong>{n}</strong><span>{l}</span></div>' for n, l in t["stats"])
    bring = "".join(f'<li><span class="num">{i+1:02d}</span><div><h4>{h}</h4><p>{p}</p></div></li>' for i, (h, p) in enumerate(t["bring"]))
    o.append(f'''
<section class="section" id="cv-{L}-sobre" data-sec="sobre">
  <div class="wrap about-grid">
    <div>
      {head(t["about_label"], t["about_title"])}
      <div class="prose">{paras}</div>
      <div class="stats">{stats}</div>
    </div>
    <div class="bring">
      <h3 class="h3">{t["bring_title"]}</h3>
      <ol>{bring}</ol>
    </div>
  </div>
</section>''')

    # TRABAJOS DESTACADOS
    cards = []
    for i, (bk, b) in enumerate(BRANDS.items()):
        bt = b[L]
        tags = "".join(f"<li>{x}</li>" for x in bt["tags"][:4])
        cards.append(f'''
    <a class="work-card{" work-card--big" if i == 0 else ""}" href="#portfolio{'-en' if L == 'en' else ''}/{bk}" style="--brand:{b["color"]}">
      {mosaic(b["cover"], b["name"])}
      <div class="work-body">
        <p class="work-meta"><span class="bdot"></span>{brand_counts[bk]} {t["pieces"]}</p>
        <h3>{b["name"]}</h3>
        <p class="work-short">{bt["desc"] if i == 0 else bt["short"]}</p>
        <ul class="tags">{tags}</ul>
        <span class="link">{t["work_cta"]} {ARROW}</span>
      </div>
    </a>''')
    o.append(f'''
<section class="section section--tint" id="cv-{L}-trabajos" data-sec="trabajos">
  <div class="wrap">
    <div class="row-head">{head(t["work_label"], t["work_title"], t["work_intro"])}
      <a class="btn btn-outline" href="#portfolio{'-en' if L == 'en' else ''}">{t["work_all"]} {ARROW}</a></div>
    <div class="work-grid">{"".join(cards)}</div>
  </div>
</section>''')

    # EXPERIENCIA
    exps = []
    for e in t["exp"]:
        items = "".join(f"<li>{x}</li>" for x in e["items"])
        note = f'<p class="exp-note">{e["note"]}</p>' if e.get("note") else ""
        link = ""
        if e.get("link"):
            link = f'<a class="link" href="#portfolio{"-en" if L == "en" else ""}/{e["link"][0]}">{e["link"][1]} {ARROW}</a>'
        exps.append(f'''
      <li class="exp{" exp--now" if e is t["exp"][0] else ""}">
        <div class="exp-when"><span>{e["when"]}</span></div>
        <div class="exp-card">
          <h3>{e["role"]}</h3>
          <p class="exp-company">{e["company"]}</p>
          {note}
          <ul class="ticks">{items}</ul>
          {link}
        </div>
      </li>''')
    o.append(f'''
<section class="section" id="cv-{L}-experiencia" data-sec="experiencia">
  <div class="wrap">
    {head(t["exp_label"], t["exp_title"])}
    <ol class="timeline">{"".join(exps)}</ol>
  </div>
</section>''')

    # FORMACIÓN + HERRAMIENTAS
    edus = "".join(f'''<article class="edu{" edu--now" if i == 0 else ""}"><span class="chip">{e["tag"]}</span><h3>{e["title"]}</h3><p class="edu-org">{e["org"]}</p><p>{e["text"]}</p></article>'''
                   for i, e in enumerate(t["edu"]))
    tools = "".join(f'<div class="tool-group"><h4>{g}</h4><ul class="pills">{"".join(f"<li>{x}</li>" for x in xs)}</ul></div>' for g, xs in t["tools"])
    o.append(f'''
<section class="section section--tint" id="cv-{L}-formacion" data-sec="formacion">
  <div class="wrap">
    {head(t["edu_label"], t["edu_title"])}
    <div class="edu-grid">{edus}</div>
  </div>
</section>
<section class="section" id="cv-{L}-herramientas" data-sec="herramientas">
  <div class="wrap">
    {head(t["tools_label"], t["tools_title"])}
    <div class="tools-grid">{tools}</div>
  </div>
</section>''')

    o.append(contact_block(L, f"cv-{L}-contacto"))
    o.append("</main>")
    return "\n".join(o)

def contact_block(L, id_):
    t = T[L]
    return f'''
<section class="contact" id="{id_}" data-sec="contacto">
  <div class="contact-bg" aria-hidden="true"></div>
  <div class="wrap contact-inner">
    {head(t["contact_label"], t["contact_title"], t["contact_text"], light=True)}
    <div class="contact-cards">
      <div class="ccard">
        <span class="ccard-ico">{ICON_MAIL}</span>
        <div><span class="ccard-label">{t["email"]}</span><a href="{MAILTO}">{EMAIL}</a></div>
        <button class="copy js-copy" type="button" data-copy="{EMAIL}" data-done="{t["copied"]}">{t["copy"]}</button>
      </div>
      <a class="ccard" href="{WA}" target="_blank" rel="noopener">
        <span class="ccard-ico">{ICON_WA}</span>
        <div><span class="ccard-label">{t["whatsapp"]}</span><span>{WHATSAPP_TXT}</span></div>
        <span class="ccard-arrow">{ARROW}</span>
      </a>
    </div>
    <div class="actions actions--center">
      <a class="btn btn-primary" href="{MAILTO}">{t["btn_email"]} {ARROW}</a>
      <button class="btn btn-ghost-light js-print" type="button">{ICON_DL} {t["btn_cv"]}</button>
    </div>
  </div>
  <footer class="footer wrap"><span class="footer-logo">Julieta <em>Gadea</em></span><span>© 2026 · {t["footer"]}</span></footer>
</section>'''

# ------------------------------------------------------------------ Portfolio
def render_pf(L):
    t = T[L]
    brand_btns = [f'<button type="button" class="seg" data-brand="all">{t["all_brands"]} <small>{COUNT}</small></button>']
    for bk, b in BRANDS.items():
        brand_btns.append(f'<button type="button" class="seg" data-brand="{bk}" style="--brand:{b["color"]}"><span class="bdot"></span>{b["name"]} <small>{brand_counts[bk]}</small></button>')
    intros = []
    for bk, b in BRANDS.items():
        bt = b[L]
        tags = "".join(f"<li>{x}</li>" for x in bt["tags"])
        intros.append(f'''
    <article class="brand-intro" data-brand-intro="{bk}" style="--brand:{b["color"]}" hidden>
      <div><p class="eyebrow">{bt["short"]}</p><h2 class="h2">{b["name"]}</h2><p class="lead">{bt["desc"]}</p></div>
      <dl><dt>{t["role"]}</dt><dd>{bt["role"]}</dd><dt>{t["deliverables"]}</dt><dd><ul class="tags">{tags}</ul></dd></dl>
    </article>''')
    return f'''
<main class="panel pf" id="pf-{L}" data-tab="portfolio" data-lang="{L}" lang="{L}" hidden>
  <section class="pf-head">
    <div class="wrap">
      <p class="eyebrow">{t["pf_label"]}</p>
      <h1 class="h1">{t["pf_title"]}</h1>
      <p class="lead">{t["pf_intro"]}</p>
      <div class="segs" role="group" aria-label="{t["f_brand"]}">{"".join(brand_btns)}</div>
    </div>
  </section>
  <section class="pf-body">
    <div class="wrap">
      {"".join(intros)}
      <p class="pf-count" aria-live="polite"></p>
      <div class="masonry"></div>
      <p class="pf-empty" hidden>{t["empty"]}</p>
      <div class="pf-more-wrap"><button type="button" class="btn btn-outline pf-more">{t["more"]}</button></div>
    </div>
  </section>
  {contact_block(L, f"pf-{L}-contacto")}
</main>'''

# ------------------------------------------------------------------ CV para imprimir / PDF
def render_print(L):
    t = T[L]
    exps = "".join(f'<div class="p-item"><div class="p-row"><strong>{e["role"]}</strong><span>{e["when"]}</span></div><em>{e["company"]}</em><ul>{"".join(f"<li>{x}</li>" for x in e["items"])}</ul></div>' for e in t["exp"])
    edus = "".join(f'<div class="p-item"><div class="p-row"><strong>{e["title"]}</strong><span>{e["tag"]}</span></div><em>{e["org"]}</em></div>' for e in t["edu"])
    tools = "".join(f'<p><strong>{g}:</strong> {", ".join(xs)}</p>' for g, xs in t["tools"])
    brands = " · ".join(f'{b["name"]}' for b in BRANDS.values())
    return f'''
<div class="print-cv" data-lang="{L}" aria-hidden="true">
  <header><h1>Julieta Gadea</h1><p class="p-role">{t["hero_role"]}</p>
  <p class="p-contact">{EMAIL} · {WHATSAPP_TXT} · julietagadea.github.io</p></header>
  <div class="p-cols">
    <div>
      <h2>{t["about_label"]}</h2>{"".join(f"<p>{p}</p>" for p in t["about_text"])}
      <h2>{t["exp_label"]}</h2>{exps}
    </div>
    <aside>
      <h2>{t["edu_label"]}</h2>{edus}
      <h2>{t["tools_label"]}</h2>{tools}
      <h2>{t["pf_label"]}</h2><p>{brands}</p><p>julietagadea.github.io/#portfolio</p>
    </aside>
  </div>
</div>'''

# ------------------------------------------------------------------ página
I18N = {L: {"disc": {k: v[L] for k, v in DISCIPLINES.items()},
            "types": {k: v[0 if L == "es" else 1] for k, v in TYPES.items()},
            "brands": {k: b["name"] for k, b in BRANDS.items()},
            "all": T[L]["all"], "more": T[L]["more"], "of": T[L]["of"], "showing": T[L]["showing"],
            "pieces": T[L]["pieces"], "title": T[L]["meta_title"],
            "tab_cv": T[L]["tab_cv"], "tab_pf": T[L]["tab_pf"], "talk": T[L]["cta_talk"],
            "subnav": T[L]["subnav"], "f_disc": T[L]["f_disc"]}
        for L in ("es", "en")}

shell = (pathlib.Path(__file__).parent / "plantilla.html").read_text(encoding="utf-8")
page = (shell
        .replace("{{PANELS}}", render_cv("es") + render_cv("en") + render_pf("es") + render_pf("en"))
        .replace("{{PRINT}}", render_print("es") + render_print("en"))
        .replace("{{DATA}}", json.dumps({"pieces": pieces, "i18n": I18N}, ensure_ascii=False, separators=(",", ":")))
        .replace("{{TITLE}}", esc(T["es"]["meta_title"]))
        .replace("{{DESC}}", esc(T["es"]["meta_desc"]))
        .replace("{{URL}}", SITE_URL)
        .replace("{{EMAIL}}", EMAIL))
(OUT / "index.html").write_text(page, encoding="utf-8")
print("ok:", COUNT, "piezas")

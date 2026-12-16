#!/usr/bin/env python3
"""Génère les deux sites autonomes (Vercel) au design system Les Barbares :
  domaines/lusineacademiedebarbier.com/   L'Usine Académie de Barbier
  domaines/mathieucourtemanche.com/       Mathieu Courtemanche

Usage : python3 scripts/build_domaines.py
Le CSS de base est copié de site/assets/site.css (même design system que lesbarbares.ca), plus quelques ajouts.
Chaque dossier est un projet Vercel prêt à déployer : pages HTML (cleanUrls), api/lead.js (formulaires),
vercel.json (redirections + en-têtes), robots.txt, sitemap.xml, llms.txt.
Test local (sert les URL propres, applique les redirections, simule /api/lead) :
  python3 scripts/serve_domaines.py domaines/lusineacademiedebarbier.com 3460
"""
import json, pathlib, time, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "domaines"
SRC_CSS = ROOT / "site" / "assets" / "site.css"
SRC_JS = ROOT / "site" / "assets" / "site.js"
VER = str(int(time.time()))
TODAY = "2026-12-16"

USINE = "https://www.lusineacademiedebarbier.com"
MATH = "https://www.mathieucourtemanche.com"
BARB = "https://lesbarbares.ca"
EN_LIGNE = "https://www.barbierenligne.com/"
TEL, TEL_HREF, TEL_LD = "514 898-0758", "tel:+15148980758", "+1-514-898-0758"
MAIL = "mathieu@lesbarbares.ca"
IG_MATH = "https://www.instagram.com/mathcourtemanche/"
FB_MATH = "https://www.facebook.com/Mathieu-Courtemanche-formateur-barbier--886404174897771/"
FB_USINE = "https://www.facebook.com/lusineacademie"

PRESS = [  # (média, citation, url ou None si l'article n'est plus en ligne)
    ("La Presse+", "Ce qui me plaît du barbier, c'est qu'on y vit une expérience, on développe des relations avec nos clients (…)", "https://plus.lapresse.ca/screens/eb603e0e-a74f-40e1-8e9a-b95e38596384__7C___0.html"),
    ("Magazine Summum", "Ce qui m'intéresse encore plus que l'événementiel, c'est le succès de nos barbiers (…)", "http://www.summummag.com/chroniques/mathieucourtemanche-jacksaloon/"),
    ("Ton Barbier", "Avec un concept aussi risqué que celui de s'implanter dans les plus petits villages (…) je suis ébahi de voir la clientèle se déplacer pour venir à notre rencontre.", "https://tonbarbier.com/2017/07/12/2-minutes-avec-mathieu-courtemanche-lentrepreneur-derriere-les-barbares/"),
    ("Montreal.tv", "Rien ne semble arrêter Mathieu Courtemanche (…)", None),
    ("TVA · Salut Bonjour", "Capsule télé : tout ce qu'il faut savoir sur la barbe.", None),
    ("Coca-Cola", "Partenariat et événement DEP.", None),
]

LIEUX = [  # (slug, nom, adresse, ville, code postal, lien itinéraire)
    ("laval", "Laval, Sainte-Rose", "135, boul. Curé-Labelle", "Laval", "H7L 2Z1", "https://www.google.com/maps/search/?api=1&query=135+Boul+Cur%C3%A9-Labelle+Laval+QC"),
    ("mirabel", "Mirabel", "17255, chemin Victor, local 105", "Mirabel", "", "https://www.google.com/maps/search/?api=1&query=17255+chemin+Victor+Mirabel+QC"),
    ("mont-saint-hilaire", "Mont-Saint-Hilaire", "290-B, boul. Sir-Wilfrid-Laurier", "Mont-Saint-Hilaire", "J3H 3N7", "https://www.google.com/maps/search/?api=1&query=290-B+Boul+Sir-Wilfrid-Laurier+Mont-Saint-Hilaire+QC"),
    ("quebec", "Québec, MenzClub", "2875, boul. Laurier, D3-110", "Québec", "G1V 2M2", "https://www.google.com/maps/search/?api=1&query=2875+Boul+Laurier+Qu%C3%A9bec+QC"),
]

esc = html.escape

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>"

def pic(src, alt, cls="", eager=False, w=None, h=None):
    dims = f' width="{w}" height="{h}"' if w and h else ""
    return f'<img src="/assets/img/{src}.webp" alt="{esc(alt)}"{dims} loading="{"eager" if eager else "lazy"}" decoding="async"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>'

def crumbs(items):
    out = ['<a href="/">Accueil</a>']
    for t, h in items:
        out.append("<span>/</span>")
        out.append(f'<a href="{h}">{t}</a>' if h else f'<span aria-current="page">{t}</span>')
    return f'<nav class="crumbs" aria-label="Fil d\'Ariane">{"".join(out)}</nav>'

def breadcrumb_ld(base, items):
    els = [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": base + "/"}]
    for i, (name, path) in enumerate(items, start=2):
        els.append({"@type": "ListItem", "position": i, "name": name, "item": base + path})
    return {"@type": "BreadcrumbList", "itemListElement": els}

def split_hero(*, crumbs_html, title, sub, lede, actions, img_src, img_alt, cap, stats, hid, iw, ih):
    sub_html = " ".join(f"<span>{x}</span>" for x in sub)
    stats_html = "".join(f"<div><dt>{l}</dt><dd>{v}</dd></div>" for v, l in stats)
    return f"""<section class="ahero" aria-labelledby="{hid}">
  <div class="ahero-copy">
    {crumbs_html}
    <h1 id="{hid}" class="rv in">{title} <span class="hero-cities">{sub_html}</span></h1>
    <div class="ahero-foot rv in">
      <p class="lede">{lede}</p>
      <div class="actions">{actions}</div>
    </div>
  </div>
  <figure class="ahero-ph rv in">{pic(img_src, img_alt, eager=True, w=iw, h=ih)}<figcaption><span>{cap[0]}</span><span>{cap[1]}</span></figcaption></figure>
  <div class="ahero-band light-2">
    <dl class="container ahero-stats rv-stagger">{stats_html}</dl>
  </div>
</section>"""

def phero(h1, lede, crumbs_html, aside_rows=None, sub=None, actions=""):
    aside = ""
    if aside_rows:
        aside = '<div class="aside">' + "".join(f'<div class="row"><strong>{a}</strong><span class="dots" aria-hidden="true"></span><span>{b}</span></div>' for a, b in aside_rows) + "</div>"
    sub_html = (' <span class="hero-cities">' + " ".join(f"<span>{x}</span>" for x in sub) + "</span>") if sub else ""
    return f"""<section class="section tight"><div class="container phero">
  {crumbs_html}
  <h1 class="rv in">{h1}{sub_html}</h1>
  <p class="lede rv in">{lede}</p>
  {f'<div class="actions lede-actions rv in">{actions}</div>' if actions else ""}
  {aside}
</div></section>"""

def band(src, alt, w, h):
    return f'<div class="phero-img rv">{pic(src, alt, w=w, h=h)}</div>'

def cta(title, label, href, light=False, secondary=None):
    sec = f'<a class="btn ghost" href="{secondary[1]}">{secondary[0]}</a>' if secondary else ""
    return f"""<section class="section {'light' if light else ''}">
  <div class="container cta rv">
    <h2>{title}</h2>
    <div class="actions"><a class="btn" href="{href}">{label} <span class="arr">→</span></a>{sec}</div>
  </div>
</section>"""

def faq_html(qas):
    return "".join(f'<details><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in qas)

def faq_ld(qas):
    import re
    strip = lambda s: re.sub(r"<[^>]+>", "", s)
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qas]}

def press_html(link_out=True):
    out = []
    for media, quote, url in PRESS:
        cite = f'<a class="link" href="{url}" target="_blank" rel="noopener">{media}</a>' if (url and link_out) else media
        out.append(f'<blockquote class="quote"{f" cite={chr(34)}{url}{chr(34)}" if url else ""}><p>« {quote} »</p><cite>{cite}</cite></blockquote>')
    return '<div class="press rv-stagger">' + "".join(out) + "</div>"

# ---------- Formulaire (Vercel Function /api/lead) ----------
def lead_form(*, site, form_id, fields_html, submit="Envoyer ma demande", note="Aucun engagement. Réponse en 48 h."):
    return f"""<form class="body form rv" id="{form_id}" method="post" action="/api/lead" data-lead>
      <input type="hidden" name="formulaire" value="{form_id}">
      <input type="hidden" name="page" value="">
      <input type="hidden" name="t" value="">
      <div class="hp" aria-hidden="true"><label for="{form_id}-site-web">Laissez ce champ vide</label><input id="{form_id}-site-web" name="site_web" tabindex="-1" autocomplete="off"></div>
      {fields_html}
      <div class="full check"><input id="{form_id}-mkt" type="checkbox" name="consentement_marketing" value="oui"><label for="{form_id}-mkt">J'accepte de recevoir par courriel ou texto les dates des prochaines cohortes et les nouvelles de {site}. Je peux me désabonner en tout temps.</label></div>
      <p class="full form-legal">Vos renseignements servent uniquement à répondre à votre demande. <a class="link" href="/confidentialite">Politique de confidentialité</a>.</p>
      <p class="full form-msg" role="alert" hidden></p>
      <div class="full actions"><button class="btn" type="submit">{submit} <span class="arr">→</span></button><span class="muted" style="font-size:.8rem">{note}</span></div>
    </form>"""

def f_input(fid, name, label, typ="text", required=True, ac=None, full=False):
    req = " required" if required else ""
    star = " *" if required else ""
    a = f' autocomplete="{ac}"' if ac else ""
    return f'<div{" class=" + chr(34) + "full" + chr(34) if full else ""}><label for="{fid}">{label}{star}</label><input id="{fid}" name="{name}" type="{typ}"{a}{req}></div>'

def f_select(fid, name, label, options, full=False):
    opts = "".join(f"<option>{o}</option>" for o in options)
    return f'<div{" class=" + chr(34) + "full" + chr(34) if full else ""}><label for="{fid}">{label}</label><select id="{fid}" name="{name}">{opts}</select></div>'

def f_text(fid, name, label, ph=""):
    return f'<div class="full"><label for="{fid}">{label}</label><textarea id="{fid}" name="{name}" rows="4"{f" placeholder={chr(34)}{ph}{chr(34)}" if ph else ""}></textarea></div>'

# ---------- Layout ----------
def layout(S, *, path, title, desc, body, graph=None, noindex=False, og=None):
    canonical = S["base"] + ("/" if path == "/" else path)
    robots = '<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    nav = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in S["nav"])
    overlay = "".join(f'<a href="{h}" onclick="toggleMenu()">{t}</a>' for h, t in S["nav"])
    schema = ld({"@context": "https://schema.org", "@graph": graph}) if graph else ""
    og_img = S["base"] + (og or "/assets/og.jpg")
    cols = "".join(f'<div class="foot-col"><p class="eyebrow plain">{h}</p><ul>{"".join(f"<li>{l}</li>" for l in items)}</ul></div>' for h, items in S["foot"])
    return f"""<!DOCTYPE html>
<html lang="fr-CA">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="fr-CA" href="{canonical}">
<link rel="alternate" hreflang="x-default" href="{canonical}">
<meta property="og:type" content="{S.get('og_type', 'website')}">
<meta property="og:locale" content="fr_CA">
<meta property="og:site_name" content="{esc(S['name'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1b1a19">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={VER}">
{schema}
</head>
<body>
<a href="#main" class="skip">Aller au contenu</a>
<header class="nav">
  <div class="container nav-in">
    <a class="logo" href="/" aria-label="{esc(S['name'])}, accueil">{S['logo']}</a>
    <ul class="nav-links">{nav}</ul>
    <div class="nav-right">
      <a class="btn desk" href="{S['cta'][1]}">{S['cta'][0]}</a>
      <button class="burger" type="button" onclick="toggleMenu()" aria-label="Ouvrir le menu" aria-controls="menu">Menu</button>
    </div>
  </div>
</header>
<nav class="overlay-menu" id="menu" aria-label="Menu mobile">
  {overlay}
  <a class="btn" href="{S['cta'][1]}" onclick="toggleMenu()">{S['cta'][0]}</a>
</nav>

<main id="main">
{body}
</main>

<footer class="footer">
  <div class="container">
    <div class="foot-grid">
      <div class="foot-brand">
        {S['foot_logo']}
        <p>{S['foot_text']}</p>
      </div>
      {cols}
    </div>
    <div class="foot-bottom">
      <span>© 2026 {esc(S['legal'])}. Tous droits réservés. <a class="link" href="/confidentialite">Confidentialité</a></span>
      <span>{S['foot_line']}</span>
      <a class="pied__credit" href="https://www.vpourdesign.com" target="_blank" rel="noopener"><span>Stratégie web</span><img class="vp-logo" src="/assets/logo-vpourdesign.webp" alt="V pour Design" width="200" height="146" loading="lazy" decoding="async"></a>
    </div>
  </div>
</footer>
<script src="/assets/site.js?v={VER}" defer></script>
</body>
</html>"""

# =====================================================================
# L'USINE ACADÉMIE DE BARBIER
# =====================================================================
U_ORG = USINE + "/#org"
M_PERSON = MATH + "/#person"
B_ORG = BARB + "/#org"

USINE_S = dict(
    base=USINE, name="L'Usine Académie de Barbier", legal="L'Usine Académie de Barbier",
    logo='<img src="/assets/logo-lusine.png" alt="L\'Usine Académie de Barbier" width="113" height="34">',
    foot_logo='<img src="/assets/logo-lusine.png" alt="L\'Usine Académie de Barbier" width="113" height="34">',
    nav=[("/formation-barbier", "Formation complète"), ("/formation-barbier-coiffeur", "Journée intensive"), ("/formateurs", "Formateurs"), ("/#lieux", "Lieux")],
    cta=("Inscription", "/inscription"),
    foot_text="École privée de barbière et barbier, fondée par Mathieu Courtemanche et reliée aux salons Les Barbares. Laval, Mirabel, Mont-Saint-Hilaire et Québec.",
    foot=[
        ("Formations", ['<a href="/formation-barbier">Formation complète, 17 semaines</a>', '<a href="/formation-barbier-coiffeur">Journée intensive coiffeuse et coiffeur</a>', f'<a href="{EN_LIGNE}" target="_blank" rel="noopener">Formation en ligne</a>', '<a href="/inscription">Inscription</a>']),
        ("L'académie", ['<a href="/formateurs">Formateurs</a>', '<a href="/#lieux">Lieux de formation</a>', '<a href="/#faq">Questions fréquentes</a>', f'<a href="{MATH}/">Mathieu Courtemanche</a>', f'<a href="{BARB}/" target="_blank" rel="noopener">Salons Les Barbares</a>']),
        ("Contact", [f'<a href="{TEL_HREF}">{TEL}</a>', f'<a href="mailto:{MAIL}">{MAIL}</a>', f'<a href="{FB_USINE}" target="_blank" rel="noopener">Facebook</a>', f'<a href="{IG_MATH}" target="_blank" rel="noopener">Instagram</a>']),
    ],
    foot_line="lusineacademiedebarbier.com · Laval · Mirabel · Mont-Saint-Hilaire · Québec",
)

def u_places():
    return [{"@type": "Place", "name": f"L'Usine Académie de Barbier, {n}", "address": {"@type": "PostalAddress", "streetAddress": a, "addressLocality": c, **({"postalCode": pc} if pc else {}), "addressRegion": "QC", "addressCountry": "CA"}} for _, n, a, c, pc, _m in LIEUX]

U_ORG_LD = {
    "@type": "EducationalOrganization", "@id": U_ORG, "name": "L'Usine Académie de Barbier", "alternateName": ["L'Usine", "L'Usine Académie"],
    "url": USINE + "/", "logo": USINE + "/assets/logo-lusine.png", "image": USINE + "/assets/og.jpg",
    "description": "École privée de barbière et barbier au Québec : formation complète de 17 semaines sans expérience requise et journée intensive pour coiffeuses et coiffeurs. Groupes de 4, stage en salon Les Barbares, plus de 100 diplômes remis.",
    "telephone": TEL_LD, "email": MAIL, "areaServed": {"@type": "AdministrativeArea", "name": "Québec"},
    "founder": {"@type": "Person", "@id": M_PERSON, "name": "Mathieu Courtemanche", "url": MATH + "/"},
    "parentOrganization": {"@type": "Organization", "@id": B_ORG, "name": "Les Barbares", "url": BARB + "/"},
    "location": u_places(), "sameAs": [FB_USINE],
    "knowsAbout": ["Formation de barbier", "Dégradé", "Skin fade", "Rasage à la lame", "Serviette chaude", "Taille de barbe"],
}
U_SITE_LD = {"@type": "WebSite", "@id": USINE + "/#site", "url": USINE + "/", "name": "L'Usine Académie de Barbier", "inLanguage": "fr-CA", "publisher": {"@id": U_ORG}}

COURSE_FULL = {
    "@type": "Course", "@id": USINE + "/formation-barbier#course", "name": "Formation complète de barbière et barbier (aucune expérience requise)",
    "description": "Formation de barbier en présentiel sur 17 semaines, une séance de 4 heures par semaine : rudiments, coupe sur marotte, modèles réels, dégradés jusqu'au skin fade, barbe et rasage à la lame, stage de 30 heures en salon, examen final et attestation, aide à l'emploi.",
    "provider": {"@id": U_ORG}, "inLanguage": "fr-CA", "educationalCredentialAwarded": "Attestation de L'Usine Académie de Barbier",
    "coursePrerequisites": "Aucune expérience requise",
    "hasCourseInstance": [{"@type": "CourseInstance", "courseMode": "onsite", "courseWorkload": "P17W", "location": p,
                           "courseSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "duration": "PT4H"}} for p in u_places()],
}
COURSE_DAY = {
    "@type": "Course", "@id": USINE + "/formation-barbier-coiffeur#course", "name": "Journée intensive de barbier pour coiffeuse et coiffeur d'expérience",
    "description": "Une journée de 13 h à 18 h en groupe de 4 maximum : coupe homme et dégradé à l'ancienne, rasage à la lame et serviette chaude, médias sociaux et expérience client. Marottes, peigne en carbone et lame en bois massif inclus.",
    "provider": {"@id": U_ORG}, "inLanguage": "fr-CA", "coursePrerequisites": "Expérience en coiffure",
    "offers": {"@type": "Offer", "price": "430", "priceCurrency": "CAD", "category": "Paid", "availability": "https://schema.org/InStock", "url": USINE + "/inscription",
               "priceSpecification": {"@type": "PriceSpecification", "price": "430", "priceCurrency": "CAD", "valueAddedTaxIncluded": False}},
    "hasCourseInstance": [{"@type": "CourseInstance", "courseMode": "onsite", "courseWorkload": "PT5H", "location": p} for p in u_places()],
}

U_FAQ = [
    ("Combien de temps dure la formation de barbier?", "La formation complète dure 17 semaines, à raison d'une séance de 4 heures par semaine, plus un stage de 30 heures en salon. La journée intensive pour coiffeuses et coiffeurs d'expérience dure 5 heures, de 13 h à 18 h."),
    ("Faut-il de l'expérience pour s'inscrire?", "Non. La formation complète s'adresse aux personnes sans expérience. Si tu es déjà coiffeuse ou coiffeur, la <a class=\"link\" href=\"/formation-barbier-coiffeur\">journée intensive</a> ajoute la barbe, le rasage et le dégradé à ta carte."),
    ("Est-ce que je reçois un diplôme?", "Oui. Une attestation de L'Usine Académie de Barbier est remise après la réussite de l'examen final de 45 minutes (coupe et barbe, supervisé). Plus de 100 diplômes ont été remis."),
    ("Où se donnent les cours?", "Dans les salons Les Barbares de Laval (Sainte-Rose), Mirabel et Mont-Saint-Hilaire, et au MenzClub de Québec. Deux places par lieu et par cohorte."),
    ("Quels sont les horaires?", "Le dimanche ou le lundi, de jour (10 h à 14 h) ou de soir (16 h à 20 h)."),
    ("Combien d'élèves par groupe?", "Quatre au maximum, pour que chaque élève ait une formatrice ou un formateur à côté de soi."),
    ("Combien coûte la formation?", "La journée intensive coûte 430 $ plus taxes. Pour la formation complète, on te donne le prix et les modalités de paiement par téléphone ou à la suite du <a class=\"link\" href=\"/inscription\">formulaire d'inscription</a>."),
    ("Quelle différence avec un DEP en coiffure?", "Le DEP est un programme public plus long. L'Usine est une école privée, en groupes de 4, donnée par des barbières et des barbiers en exercice, dans de vrais salons, avec un lien direct vers l'emploi chez Les Barbares."),
    ("Est-ce qu'il existe une formation en ligne?", f"Oui. <a class=\"link\" href=\"{EN_LIGNE}\" target=\"_blank\" rel=\"noopener\">L'atelier du barbier</a> reprend la progression de Mathieu Courtemanche en vidéo, à ton rythme. Elle complète bien la formation en salon."),
]

def u_lieux_rows():
    rows = []
    for i, (slug, n, a, c, pc, maps) in enumerate(LIEUX, 1):
        rows.append(f'<a class="row-item" id="{slug}" href="{maps}" target="_blank" rel="noopener"><span class="n">{i}</span><h3>{n}</h3><span class="meta">{a}{", " + pc if pc else ""} · 2 places</span></a>')
    return '<div class="rows rv-stagger">' + "".join(rows) + "</div>"

U_MODULES = """<div class="rows rv-stagger">
      <div class="row-item"><span class="n">1</span><h3>L'univers des barbiers</h3><span class="meta">Théorie utile</span><p class="desc">Les réponses à tes questions, en petit groupe privé, avec des barbières et des barbiers d'expérience. Tu apprends sans nervosité.</p></div>
      <div class="row-item"><span class="n">2</span><h3>La recette des Barbares</h3><span class="meta">Pratique</span><p class="desc">De vrais clients volontaires, tous les types de cheveux, et le service qui les fait revenir. Tu n'auras plus peur de prendre une chaise.</p></div>
      <div class="row-item"><span class="n">3</span><h3>Un retour à l'ancienne</h3><span class="meta">Signature</span><p class="desc">La lame et la serviette chaude, l'expérience des barbiers d'autrefois, avec une précision hors du commun.</p></div>
    </div>"""

def usine_pages():
    S = USINE_S
    P = {}

    # ----- ACCUEIL -----
    body = split_hero(
        crumbs_html="", title="L'Usine Académie de Barbier", sub=["Laval", "Mirabel", "Mont-Saint-Hilaire", "Québec"],
        lede="L'Usine forme des barbières et des barbiers dans les salons Les Barbares. Formation complète de 17 semaines sans expérience requise, ou journée intensive de 430 $ pour coiffeuses et coiffeurs. Groupes de 4, vrais clients, stage, attestation et aide à l'emploi.",
        actions='<a class="btn" href="/inscription">Réserve ta place <span class="arr">→</span></a><a class="link" href="#parcours">Voir les deux parcours</a>',
        img_src="equipe-salon", img_alt="Deux barbiers Les Barbares au travail sous l'enseigne lumineuse du salon", cap=("Pratique en salon", "Groupes de 4"),
        stats=[("100+", "Diplômes remis"), ("4", "Élèves max par groupe"), ("17", "Semaines de formation"), ("30", "Heures de stage en salon")], hid="hero-t", iw=1188, ih=1184)
    body += f"""
<section class="section light" id="parcours">
  <div class="container">
    <div class="sec-head rv"><span class="num">Formations</span><h2>Deux parcours</h2><div class="side"><p>Aucune expérience? Prends la formation complète. Déjà coiffeuse ou coiffeur? La journée intensive ajoute la barbe, le rasage et le dégradé à ta carte.</p></div></div>
    <div class="rows rv-stagger">
      <a class="row-item" href="/formation-barbier"><span class="n">1</span><h3>Formation complète de barbière et barbier</h3><span class="meta">17 semaines · aucune expérience</span><p class="desc">Une séance par semaine, de jour ou de soir. Marotte, modèles réels, dégradés jusqu'au skin fade, barbe et lame, stage de 30 heures, examen, attestation.</p></a>
      <a class="row-item" href="/formation-barbier-coiffeur"><span class="n">2</span><h3>Journée intensive pour coiffeuse et coiffeur</h3><span class="meta">1 journée · 430 $ + taxes</span><p class="desc">De 13 h à 18 h : coupe homme et dégradé à l'ancienne, rasage à la lame et serviette chaude, médias sociaux et expérience client.</p></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="container statement rv">
    <p class="eyebrow">L'école</p>
    <h2>Une école reliée à un employeur : tu apprends dans nos salons, avec nos clientes et nos clients, puis on t'aide à trouver ta chaise.</h2>
  </div>
</section>

<section class="section smoke">
  <div class="container">
    <div class="sec-head rv"><span class="num">La méthode</span><h2>Trois modules</h2><div class="side"><p>La même recette depuis le premier groupe : comprendre, pratiquer sur de vraies personnes, puis maîtriser la lame.</p></div></div>
    {U_MODULES}
  </div>
</section>

<section class="section">
  <div class="container split rv">
    <div class="media">{pic("mathieu-casquette", "Mathieu Courtemanche, fondateur de L'Usine, pendant une coupe", w=944, h=1186)}</div>
    <div class="copy">
      <p class="eyebrow">Le fondateur</p>
      <h3 class="blk-t">Mathieu Courtemanche</h3>
      <p class="muted">Barbier depuis 19 ans, formé chez Schorem à Rotterdam, propriétaire des salons Les Barbares et des produits Barbex Montréal. Il a bâti une équipe de formatrices et de formateurs qui coupent encore tous les jours.</p>
      <div class="actions mt-4"><a class="btn ghost" href="/formateurs">Les formateurs</a><a class="link" href="{MATH}/">Son parcours</a></div>
    </div>
  </div>
</section>

<section class="section light-2" id="lieux">
  <div class="container">
    <div class="sec-head rv"><span class="num">Lieux</span><h2>Lieux de formation</h2><div class="side"><p>Deux places par lieu et par cohorte. Le dimanche ou le lundi, de 10 h à 14 h ou de 16 h à 20 h.</p></div></div>
    {u_lieux_rows()}
  </div>
</section>

<section class="section light" id="notoriete">
  <div class="container">
    <div class="sec-head rv"><span class="num">Notoriété</span><h2>Dans les médias</h2><div class="side"><p>Mathieu Courtemanche et Les Barbares ont été vus dans La Presse+, Summum, Ton Barbier et à Salut Bonjour.</p></div></div>
    {press_html()}
  </div>
</section>

<section class="section" id="faq">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Questions fréquentes</p><h2 class="aside-t">Avant de t'inscrire</h2></div></div>
    <div class="body faq rv">{faq_html(U_FAQ)}</div>
  </div>
</section>
"""
    body += cta("Réserve ta place", "Inscription", "/inscription", light=True, secondary=("Appeler Mathieu", TEL_HREF))
    P["index.html"] = dict(path="/", title="Formation barbier au Québec | L'Usine Académie de Barbier",
                           desc="Cours de barbier à Laval, Mirabel, Mont-Saint-Hilaire et Québec : 17 semaines sans expérience ou journée de 430 $ pour coiffeuses et coiffeurs. Groupes de 4.",
                           body=body, graph=[U_ORG_LD, U_SITE_LD, {"@type": "WebPage", "@id": USINE + "/#webpage", "url": USINE + "/", "name": "L'Usine Académie de Barbier", "isPartOf": {"@id": USINE + "/#site"}, "about": {"@id": U_ORG}, "inLanguage": "fr-CA"}, faq_ld(U_FAQ)])

    # ----- FORMATION COMPLÈTE -----
    full_faq = U_FAQ[:4] + [U_FAQ[6]]
    body = phero("Formation barbier", "La formation complète de L'Usine Académie de Barbier dure 17 semaines et ne demande aucune expérience. Une séance de 4 heures par semaine en groupe de 4, dans un salon Les Barbares, puis un stage de 30 heures, un examen supervisé, une attestation et de l'aide pour trouver ton emploi.",
                 crumbs([("Formation complète", None)]), sub=["17 semaines", "Aucune expérience"],
                 aside_rows=[("Durée", "17 semaines"), ("Séance", "4 h par semaine"), ("Horaire", "Dim. ou lun., jour ou soir"), ("Groupe", "4 élèves max"), ("Stage", "30 h en salon"), ("Examen", "45 min, supervisé")],
                 actions='<a class="btn" href="/inscription">Réserve ta place <span class="arr">→</span></a><a class="link" href="#programme">Le programme</a>')
    body += band("coupe-miroirs", "Élève barbier qui pratique un dégradé sur un client devant les miroirs du salon", 1600, 1999)
    body += """
<section class="section" id="programme">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Programme</p><h2 class="aside-t">Six étapes</h2><p class="muted mt-4">Du premier peigne à ta première chaise. On installe les gestes sur marotte, puis on passe à de vraies têtes.</p></div></div>
    <div class="body rv">
      <div class="steps">
        <div class="step"><span class="n">1</span><div><h3>Les rudiments</h3><p>L'univers du barbier, les outils, leur entretien, l'image professionnelle.</p></div></div>
        <div class="step"><span class="n">2</span><div><h3>Initiation</h3><p>Coupe sur marotte : cheveux longs, mi-longs et courts.</p></div></div>
        <div class="step"><span class="n">3</span><div><h3>Modèles</h3><p>Pratique sur modèles réels : dégradés de base, dégradés simples, style à l'ancienne, skin fade.</p></div></div>
        <div class="step"><span class="n">4</span><div><h3>Barbes</h3><p>Produits, serviette chaude, stérilisation et salubrité, assurances et prévention des infections, technique de lame, rasage et entretien de la barbe.</p></div></div>
        <div class="step"><span class="n">5</span><div><h3>Stage</h3><p>Stage en salon Les Barbares avec objectifs, encadré par l'équipe.</p></div><span class="dur">30 h</span></div>
        <div class="step"><span class="n">6</span><div><h3>Examen et emploi</h3><p>Examen final supervisé (coupe et barbe), attestation, puis aide à la recherche d'emploi avec suivi.</p></div><span class="dur">45 min</span></div>
      </div>
    </div>
  </div>
</section>

<section class="section smoke">
  <div class="container">
    <div class="sec-head rv"><span class="num">La méthode</span><h2>Trois modules</h2></div>
    """ + U_MODULES + """
  </div>
</section>

<section class="section light-2">
  <div class="container">
    <div class="sec-head rv"><span class="num">Horaires et lieux</span><h2>Où et quand</h2><div class="side"><p>De jour : dimanche ou lundi, 10 h à 14 h. De soir : dimanche ou lundi, 16 h à 20 h. Québec : le dimanche.</p></div></div>
    """ + u_lieux_rows() + f"""
  </div>
</section>

<section class="section">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Questions</p><h2 class="aside-t">Formation complète</h2></div></div>
    <div class="body faq rv">{faq_html(full_faq)}</div>
  </div>
</section>
"""
    body += cta("Prochaine cohorte", "Réserve ta place", "/inscription", light=True)
    P["formation-barbier.html"] = dict(path="/formation-barbier", title="Formation barbier complète, 17 semaines | L'Usine",
        desc="Cours de barbier pour débutants : 17 semaines, 4 h par semaine, groupes de 4, stage de 30 h en salon Les Barbares, examen et attestation. Aucune expérience requise.",
        body=body, graph=[COURSE_FULL, breadcrumb_ld(USINE, [("Formation complète", "/formation-barbier")]), faq_ld(full_faq)])

    # ----- JOURNÉE INTENSIVE -----
    day_faq = [
        ("À qui s'adresse la journée intensive?", "Aux coiffeuses et aux coiffeurs qui ont déjà de l'expérience et qui veulent ajouter la coupe homme, le dégradé à l'ancienne, la barbe et le rasage à la lame à leurs services."),
        ("Combien coûte la journée?", "430 $ plus taxes, matériel inclus : marottes de pratique, peigne de coupe en carbone et lame à l'ancienne en bois massif."),
        ("Y a-t-il de la pratique sur modèles?", "Oui. La journée inclut de la pratique sur modèles pour peaufiner la tondeuse et la lame, avec une formatrice ou un formateur à côté de toi. On te précise à l'inscription comment les modèles sont prévus."),
        ("Combien de personnes par groupe?", "Quatre au maximum. C'est intime et privé."),
    ]
    body = phero("Journée intensive barbier", "Une journée de 13 h à 18 h pour les coiffeuses et les coiffeurs d'expérience : coupe homme et dégradé à l'ancienne, rasage à la lame et serviette chaude, médias sociaux et expérience client. 430 $ plus taxes, matériel inclus, 4 personnes au maximum.",
                 crumbs([("Journée intensive", None)]), sub=["Coiffeuses", "Coiffeurs"],
                 aside_rows=[("Tarif", "430 $ + taxes"), ("Horaire", "13 h à 18 h"), ("Groupe", "4 max"), ("Prérequis", "Expérience en coiffure"), ("Pratique", "Sur modèles")],
                 actions='<a class="btn" href="/inscription?programme=intensive">Réserve ta journée <span class="arr">→</span></a>')
    body += band("rasage-lame", "Rasage à la lame et serviette chaude, technique des barbiers à l'ancienne", 1400, 1750)
    body += f"""
<section class="section">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Déroulement</p><h2 class="aside-t">Trois parties</h2><p class="muted mt-4">La journée est donnée par un membre d'expérience de l'équipe Les Barbares.</p></div></div>
    <div class="body rv">
      <div class="steps">
        <div class="step"><span class="n">1</span><div><h3>Coupe homme et dégradé</h3><p>Termes et outils, contrôle et entretien de l'équipement, image professionnelle. Démo cheveux mi-longs, puis dégradé à zéro (skin fade).</p></div><span class="dur">2 h</span></div>
        <div class="step"><span class="n">2</span><div><h3>Rasage à l'ancienne</h3><p>Dégradé et taille de la barbe, produits, serviette chaude, lame, stérilisation des outils, rasage de près. Pratique sur modèles.</p></div><span class="dur">2 h</span></div>
        <div class="step"><span class="n">3</span><div><h3>Médias sociaux et expérience client</h3><p>Reconnaître du bon contenu, le publier, remplir ton agenda. Et l'art de soigner l'expérience en chaise.</p></div><span class="dur">1 h</span></div>
      </div>
    </div>
  </div>
</section>

<section class="section light">
  <div class="container grid2 rv" style="align-items:start;gap:var(--s5)">
    <div class="offer hl" style="background:transparent">
      <span class="k">Tarif</span>
      <div class="price">430 $<small>+ taxes · journée complète</small></div>
      <ul><li>Marottes de pratique</li><li>Peigne de coupe en carbone</li><li>Lame à l'ancienne en bois massif</li><li>Groupe de 4 maximum</li></ul>
      <a class="btn" href="/inscription?programme=intensive">Réserve ta journée <span class="arr">→</span></a>
    </div>
    <div>
      <p class="eyebrow">Questions</p>
      <div class="faq mt-4">{faq_html(day_faq)}</div>
    </div>
  </div>
</section>
"""
    body += cta("Ajoute la barbe à ta carte", "Réserve ta journée", "/inscription?programme=intensive", secondary=("Formation complète", "/formation-barbier"))
    P["formation-barbier-coiffeur.html"] = dict(path="/formation-barbier-coiffeur", title="Formation barbier pour coiffeuses et coiffeurs | L'Usine",
        desc="Journée intensive pour coiffeuses et coiffeurs : dégradé à l'ancienne, skin fade, rasage à la lame, serviette chaude. 430 $ + taxes, 13 h à 18 h, groupes de 4.",
        body=body, graph=[COURSE_DAY, breadcrumb_ld(USINE, [("Journée intensive", "/formation-barbier-coiffeur")]), faq_ld(day_faq)])

    # ----- FORMATEURS -----
    team = [
        ("Mathieu Courtemanche", "Fondateur · formateur", "Barbier depuis 19 ans, formé en Europe chez Schorem. Il a coiffé des artistes à Osheaga et au Grand Prix de Montréal, a été artiste portfolio pour L'Oréal Professionnel et est commandité par Wahl. Propriétaire des Barbares et des produits Barbex Montréal.", MATH + "/"),
        ("Jenn Codey", "Formatrice · copropriétaire, Mirabel", "Elle maîtrise l'art du barbier et possède l'une des plus importantes clientèles du réseau. Copropriétaire du salon de Mirabel, elle forme la relève avec rigueur.", None),
        ("Marie-Michelle", "Formatrice", "Forte d'un bagage en arts visuels, elle lit les structures et les volumes comme peu de gens. Elle se perfectionne sans cesse auprès de barbières, de barbiers et de coiffeurs de partout dans le monde.", None),
        ("Johanie", "Formatrice", "Elle a bâti l'une des plus importantes clientèles de la bannière et coupé des artistes internationaux à Osheaga, îleSoniq et au Grand Prix de Montréal. Formée par Glassbox, Hugo l'artiste et Mathieu Courtemanche.", None),
        ("Jonathan Forget", "Formateur", "Formé chez Glassbox et passé par la formation complète des Barbares. Spécialiste de la tondeuse et des techniques aux ciseaux. Sa devise : le service client et la finition sont la clé.", None),
        ("Alexandre", "Formateur", "Formé chez Glassbox, à Toronto, il a eu la progression la plus rapide de l'équipe. Toujours à la fine pointe de la mode masculine.", None),
    ]
    rows = []
    for i, (n, role, bio, url) in enumerate(team, 1):
        tag = "a" if url else "div"
        href = f' href="{url}"' if url else ""
        rows.append(f'<{tag} class="row-item"{href}><span class="n">{i}</span><h3>{n}</h3><span class="meta">{role}</span><p class="desc">{bio}</p></{tag}>')
    body = phero("Formateurs", "Les formatrices et les formateurs de L'Usine sont des barbières et des barbiers en exercice dans les salons Les Barbares. Tu apprends de gens qui coupent tous les jours, formés chez Schorem, Glassbox et auprès des meilleurs.",
                 crumbs([("Formateurs", None)]), sub=["Barbières", "Barbiers", "En exercice"])
    body += band("equipe-salon-2", "Mathieu Courtemanche et un barbier de l'équipe Les Barbares au travail", 1166, 1178)
    body += f"""
<section class="section">
  <div class="container">
    <div class="sec-head rv"><span class="num">L'équipe</span><h2>Six formateurs</h2><div class="side"><p>La formation vous est donnée par l'un des membres d'expérience de l'équipe, selon le lieu et l'horaire choisis.</p></div></div>
    <div class="rows rv-stagger">{"".join(rows)}</div>
  </div>
</section>
"""
    body += cta("Apprends avec eux", "Réserve ta place", "/inscription", light=True)
    team_ld = {"@type": "ItemList", "name": "Formateurs de L'Usine Académie de Barbier", "itemListElement": [
        {"@type": "ListItem", "position": i, "item": ({"@type": "Person", "@id": M_PERSON, "name": n, "url": url} if url else {"@type": "Person", "name": n, "jobTitle": role.split(" · ")[0], "worksFor": {"@id": U_ORG}})}
        for i, (n, role, bio, url) in enumerate(team, 1)]}
    P["formateurs.html"] = dict(path="/formateurs", title="Formateurs barbiers | L'Usine Académie de Barbier",
        desc="Mathieu Courtemanche, Jenn Codey, Marie-Michelle, Johanie, Jonathan Forget et Alexandre : barbières et barbiers en exercice chez Les Barbares.",
        body=body, graph=[team_ld, breadcrumb_ld(USINE, [("Formateurs", "/formateurs")])])

    # ----- INSCRIPTION -----
    fields = (f_input("i-prenom", "prenom", "Prénom", ac="given-name") + f_input("i-nom", "nom", "Nom", ac="family-name")
              + f_input("i-courriel", "courriel", "Courriel", "email", ac="email") + f_input("i-tel", "telephone", "Téléphone", "tel", ac="tel")
              + f_select("i-prog", "programme", "Programme", ["Formation complète (aucune expérience)", "Journée intensive (coiffeuse ou coiffeur)", "Je ne sais pas encore"])
              + f_select("i-lieu", "lieu", "Lieu souhaité", ["Laval, Sainte-Rose", "Mirabel", "Mont-Saint-Hilaire", "Québec", "Peu importe"])
              + f_select("i-horaire", "horaire", "Horaire", ["De jour (10 h à 14 h)", "De soir (16 h à 20 h)", "Peu importe"], full=True)
              + f_text("i-msg", "message", "Parle-nous de toi", "Expérience, disponibilités, questions"))
    body = phero("Inscription", "Remplis le formulaire : on te rappelle dans les 48 heures pour confirmer le programme, le lieu, l'horaire et les modalités de paiement. Aucun engagement.",
                 crumbs([("Inscription", None)]),
                 aside_rows=[("Téléphone", f'<a class="link" href="{TEL_HREF}">{TEL}</a>'), ("Courriel", f'<a class="link" href="mailto:{MAIL}">{MAIL}</a>'), ("Réponse", "48 h")])
    body += f"""
<section class="section" id="informations">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Inscription</p><h2 class="aside-t">Réserve ta place</h2><p class="muted mt-4">Deux places par lieu et par cohorte. Les groupes se remplissent vite.</p><p class="muted">Formation complète ou journée intensive : <a class="link" href="/#parcours">comparer les deux</a>.</p></div></div>
    {lead_form(site="L'Usine Académie de Barbier", form_id="inscription", fields_html=fields)}
  </div>
</section>
<script>(function(){{var p=new URLSearchParams(location.search).get('programme');if(p==='intensive'){{var s=document.getElementById('i-prog');if(s)s.selectedIndex=1;}}}})();</script>
"""
    P["inscription.html"] = dict(path="/inscription", title="Inscription formation barbier | L'Usine Académie",
        desc="Inscris-toi à la formation de barbier de L'Usine : formation complète de 17 semaines ou journée intensive. Réponse en 48 h. 514 898-0758.",
        body=body, graph=[breadcrumb_ld(USINE, [("Inscription", "/inscription")]), {"@type": "ContactPage", "url": USINE + "/inscription", "about": {"@id": U_ORG}}])

    P.update(common_pages(S, contact_href="/inscription", who="L'Usine Académie de Barbier"))
    return P

# =====================================================================
# MATHIEU COURTEMANCHE
# =====================================================================
MATH_S = dict(
    base=MATH, name="Mathieu Courtemanche", legal="Mathieu Courtemanche", og_type="profile",
    logo='<span class="wordmark">Mathieu Courtemanche</span>',
    foot_logo='<p class="wordmark">Mathieu Courtemanche</p>',
    nav=[("/#formateur", "Parcours"), ("/#formations", "Formations"), ("/#notorit", "Médias"), ("/#entreprises", "Entreprises")],
    cta=("Écrire à Mathieu", "/#formulaire"),
    foot_text="Barbier, fondateur des salons Les Barbares et de L'Usine Académie de Barbier, formateur au Québec.",
    foot=[
        ("Se former", [f'<a href="{USINE}/formation-barbier">Formation complète</a>', f'<a href="{USINE}/formation-barbier-coiffeur">Journée intensive</a>', f'<a href="{EN_LIGNE}" target="_blank" rel="noopener">Formation en ligne</a>']),
        ("Entreprises", [f'<a href="{BARB}/" target="_blank" rel="noopener">Les Barbares</a>', f'<a href="{USINE}/">L\'Usine Académie de Barbier</a>', '<a href="https://www.barbexmontreal.com/" target="_blank" rel="noopener">Barbex Montréal</a>']),
        ("Contact", [f'<a href="{TEL_HREF}">{TEL}</a>', f'<a href="mailto:{MAIL}">{MAIL}</a>', f'<a href="{IG_MATH}" target="_blank" rel="noopener">Instagram</a>', f'<a href="{FB_MATH}" target="_blank" rel="noopener">Facebook</a>']),
    ],
    foot_line="mathieucourtemanche.com · Barbier · Fondateur · Formateur",
)

def math_pages():
    S = MATH_S
    P = {}
    faq = [
        ("Qui est Mathieu Courtemanche?", "Mathieu Courtemanche est un barbier québécois qui compte 19 ans de métier. Formé chez Schorem à Rotterdam, il est le propriétaire des salons Les Barbares (Laval, Mirabel, La Prairie, Mont-Saint-Hilaire), le fondateur de L'Usine Académie de Barbier et le créateur de la formation en ligne L'atelier du barbier."),
        ("Où suivre une formation avec Mathieu Courtemanche?", f"En personne à <a class=\"link\" href=\"{USINE}/\">L'Usine Académie de Barbier</a>, à Laval, Mirabel, Mont-Saint-Hilaire et Québec, ou en ligne avec <a class=\"link\" href=\"{EN_LIGNE}\" target=\"_blank\" rel=\"noopener\">L'atelier du barbier</a>."),
        ("Combien coûte la formation pour coiffeuses et coiffeurs?", f"La journée intensive coûte 430 $ plus taxes, de 13 h à 18 h, en groupe de 4 maximum. <a class=\"link\" href=\"{USINE}/formation-barbier-coiffeur\">Voir le programme</a>."),
        ("Comment joindre Mathieu Courtemanche?", f"Par le formulaire de cette page, au <a class=\"link\" href=\"{TEL_HREF}\">{TEL}</a>, par courriel à {MAIL} ou sur Instagram, <a class=\"link\" href=\"{IG_MATH}\" target=\"_blank\" rel=\"noopener\">@mathcourtemanche</a>."),
    ]
    fields = (f_input("m-nom", "nom", "Nom", ac="name") + f_input("m-courriel", "courriel", "Courriel", "email", ac="email")
              + f_input("m-tel", "telephone", "Téléphone", "tel", ac="tel", full=True)
              + f_select("m-cours", "programme", "Votre demande", ["Formation complète de barbier (aucune expérience)", "Journée intensive (coiffeuse ou coiffeur)", "Formation en ligne L'atelier du barbier", "Médias, conférence ou collaboration", "Autre demande"], full=True)
              + f_text("m-msg", "message", "Questions ou message"))
    body = split_hero(
        crumbs_html="", title="Mathieu Courtemanche", sub=["Barbier", "Fondateur", "Formateur"],
        lede="Barbier depuis 19 ans, Mathieu Courtemanche a fondé les salons Les Barbares et L'Usine Académie de Barbier, la formation de barbier qui a remis plus de 100 diplômes au Québec. Plus de 2 300 élèves suivent aussi sa formation en ligne.",
        actions='<a class="btn" href="#formulaire">Écrire à Mathieu <span class="arr">→</span></a><a class="link" href="#formations">Se former avec lui</a>',
        img_src="mathieu-casquette", img_alt="Mathieu Courtemanche, barbier, pendant une coupe", cap=("Formé chez Schorem", "Rotterdam"),
        stats=[("19", "Années de métier"), ("4", "Salons Les Barbares"), ("100+", "Diplômes remis"), ("2 300+", "Élèves en ligne")], hid="mc-t", iw=944, ih=1186)
    press_rows = "".join(
        f'<{"a" if url else "div"} class="row-item"{f" href={chr(34)}{url}{chr(34)} target=_blank rel=noopener" if url else ""}><span class="n">{i}</span><h3>{media}</h3><span class="meta">{"Article" if url else "Archive"}</span><p class="desc">« {q} »</p></{"a" if url else "div"}>'
        for i, (media, q, url) in enumerate(PRESS, 1))
    body += f"""
<section class="section" id="formateur">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Parcours</p><h2 class="aside-t">Dix-neuf ans de métier</h2><p class="tagline mt-4">Il a décidé que les petites villes méritaient elles aussi un salon à la hauteur.</p></div></div>
    <div class="body rv">
      <h3>Formé chez les meilleurs</h3>
      <p class="muted">Mathieu Courtemanche cumule 19 années dans la coiffure et le barbier. Il s'est formé en Europe chez Schorem, à Rotterdam, une référence mondiale du barbier à l'ancienne. Il a coiffé des artistes à Osheaga et au Grand Prix de Montréal, a été artiste portfolio pour L'Oréal Professionnel et est commandité par Wahl.</p>
      <h3>Les Barbares</h3>
      <p class="muted">Il a ouvert ses salons là où personne n'osait : La Prairie, Laval, Mont-Saint-Hilaire, Mirabel. Un pari jugé risqué, salué depuis par la presse. Il a aussi lancé les produits Les Barbares et Barbex Montréal.</p>
      <h3>Formateur</h3>
      <p class="muted">Il a fondé L'Usine Académie de Barbier, puis L'atelier du barbier, sa formation en ligne. Avec son équipe, il a formé des centaines de personnes qui vivent aujourd'hui du métier.</p>
      <h3>Ce qu'il enseigne</h3>
      <ul><li>La coupe homme et le dégradé à l'ancienne, skin fade compris</li><li>Le rasage à la lame, la serviette chaude, la stérilisation</li><li>L'expérience client et les médias sociaux pour remplir son agenda</li><li>Le métier d'entrepreneur : ouvrir, gérer et faire vivre un salon</li></ul>
    </div>
  </div>
</section>

<section class="section smoke">
  <div class="container split rv">
    <div class="media">{pic("equipe-salon", "Mathieu Courtemanche avec un barbier de son équipe, dans un salon Les Barbares", w=1188, h=1184)}</div>
    <div class="copy">
      <p class="eyebrow">Sa promesse aux élèves</p>
      <h3 class="blk-t">Ta première chaise</h3>
      <p class="muted">Mathieu est passé par là : il voulait devenir un barbier accompli et cherchait les meilleures formations. Il a bâti L'Usine pour que, d'ici quelques mois, tu sois prête ou prêt à accueillir tes premiers clients, avec confiance.</p>
    </div>
  </div>
</section>

<section class="section light" id="formations">
  <div class="container">
    <div class="sec-head rv"><span class="num">Formations</span><h2>Se former avec Mathieu</h2><div class="side"><p>En salon avec son équipe, ou en ligne à ton rythme. Formation no 1 au Québec, plus de 100 diplômes remis.</p></div></div>
    <div class="rows rv-stagger">
      <a class="row-item" href="{USINE}/formation-barbier"><span class="n">1</span><h3>Formation complète de barbière et barbier</h3><span class="meta">L'Usine · 17 semaines</span><p class="desc">Aucune expérience requise. Groupes de 4, modèles réels, barbe et lame, stage de 30 heures, examen et attestation.</p></a>
      <a class="row-item" href="{USINE}/formation-barbier-coiffeur"><span class="n">2</span><h3>Journée intensive pour coiffeuse et coiffeur</h3><span class="meta">L'Usine · 430 $ + taxes</span><p class="desc">Coupe homme et dégradé à l'ancienne, rasage à la lame, médias sociaux et expérience client. De 13 h à 18 h.</p></a>
      <a class="row-item" href="{EN_LIGNE}" target="_blank" rel="noopener"><span class="n">3</span><h3>L'atelier du barbier</h3><span class="meta">En ligne · à ton rythme</span><p class="desc">La progression de Mathieu en vidéo, du dégradé de base au module Master, avec attestation.</p></a>
    </div>
  </div>
</section>

<section class="section" id="notorit">
  <div class="container">
    <div class="sec-head rv"><span class="num">Notoriété</span><h2>Dans les médias</h2><div class="side"><p>Articles, capsules télé et partenariats autour de Mathieu Courtemanche et des Barbares.</p></div></div>
    <div class="rows rv-stagger">{press_rows}</div>
  </div>
</section>

<section class="section light-2" id="entreprises">
  <div class="container">
    <div class="sec-head rv"><span class="num">Entreprises</span><h2>Ses entreprises</h2></div>
    <div class="rows rv-stagger">
      <a class="row-item" href="{BARB}/" target="_blank" rel="noopener"><span class="n">1</span><h3>Les Barbares</h3><span class="meta">Salons · lesbarbares.ca</span><p class="desc">Coiffure et barbier pour femmes et hommes à Laval, Mirabel, La Prairie et Mont-Saint-Hilaire.</p></a>
      <a class="row-item" href="{USINE}/"><span class="n">2</span><h3>L'Usine Académie de Barbier</h3><span class="meta">École · lusineacademiedebarbier.com</span><p class="desc">L'école privée de barbière et barbier, reliée aux salons Les Barbares.</p></a>
      <a class="row-item" href="https://www.barbexmontreal.com/" target="_blank" rel="noopener"><span class="n">3</span><h3>Barbex Montréal</h3><span class="meta">Produits · barbexmontreal.com</span><p class="desc">Produits de coiffage et de barbe pensés par des barbiers.</p></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Questions fréquentes</p><h2 class="aside-t">En bref</h2></div></div>
    <div class="body faq rv">{faq_html(faq)}</div>
  </div>
</section>

<section class="section light" id="formulaire">
  <div class="container prose">
    <div class="side"><div class="sticky"><p class="eyebrow">Inscription · Informations</p><h2 class="aside-t">Écrire à Mathieu</h2><p class="muted mt-4">Cours de barbier, formation en ligne, médias ou collaboration : réponse dans les 48 heures.</p><p class="muted">Téléphone : <a class="link" href="{TEL_HREF}">{TEL}</a><br>Instagram : <a class="link" href="{IG_MATH}" target="_blank" rel="noopener">@mathcourtemanche</a></p></div></div>
    {lead_form(site="Mathieu Courtemanche et L'Usine Académie de Barbier", form_id="contact-mathieu", fields_html=fields, submit="Envoyer")}
  </div>
</section>
"""
    person = {
        "@type": "Person", "@id": M_PERSON, "name": "Mathieu Courtemanche", "givenName": "Mathieu", "familyName": "Courtemanche",
        "url": MATH + "/", "image": MATH + "/assets/img/mathieu-portrait.webp",
        "jobTitle": "Barbier, fondateur et formateur", "description": "Barbier québécois depuis 19 ans, formé chez Schorem (Rotterdam), propriétaire des salons Les Barbares, fondateur de L'Usine Académie de Barbier et créateur de la formation en ligne L'atelier du barbier.",
        "telephone": TEL_LD, "email": MAIL, "nationality": {"@type": "Country", "name": "Canada"},
        "homeLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressRegion": "QC", "addressCountry": "CA"}},
        "worksFor": {"@type": "Organization", "@id": B_ORG, "name": "Les Barbares", "url": BARB + "/"},
        "founder": [{"@type": "Organization", "@id": B_ORG, "name": "Les Barbares"}, {"@type": "EducationalOrganization", "@id": U_ORG, "name": "L'Usine Académie de Barbier", "url": USINE + "/"}],
        "alumniOf": {"@type": "Organization", "name": "Schorem", "address": {"@type": "PostalAddress", "addressLocality": "Rotterdam", "addressCountry": "NL"}},
        "knowsAbout": ["Barbier", "Formation de barbier", "Dégradé", "Skin fade", "Rasage à la lame", "Serviette chaude", "Gestion de salon de barbier"],
        "sameAs": [IG_MATH, FB_MATH],
        "subjectOf": [{"@type": "Article", "publisher": {"@type": "Organization", "name": m}, "url": u} for m, q, u in PRESS if u],
    }
    profile = {"@type": "ProfilePage", "@id": MATH + "/#profile", "url": MATH + "/", "name": "Mathieu Courtemanche, barbier et formateur", "inLanguage": "fr-CA", "mainEntity": {"@id": M_PERSON}, "dateModified": TODAY}
    site_ld = {"@type": "WebSite", "@id": MATH + "/#site", "url": MATH + "/", "name": "Mathieu Courtemanche", "inLanguage": "fr-CA", "publisher": {"@id": M_PERSON}}
    P["index.html"] = dict(path="/", title="Mathieu Courtemanche, barbier et formateur au Québec",
        desc="Barbier depuis 19 ans, formé chez Schorem, fondateur des salons Les Barbares et de L'Usine Académie de Barbier. Formations de barbier en salon et en ligne.",
        body=body, graph=[person, profile, site_ld, faq_ld(faq)])
    P.update(common_pages(S, contact_href="/#formulaire", who="Mathieu Courtemanche"))
    return P

# ---------- Pages communes : merci, confidentialité, 404 ----------
def common_pages(S, contact_href, who):
    P = {}
    body = phero("Merci", "Votre demande est bien reçue. On vous répond dans les 48 heures, par téléphone ou par courriel. Pour une réponse plus rapide, appelez au " + f'<a class="link" href="{TEL_HREF}">{TEL}</a>.', crumbs([("Merci", None)]),
                 actions=f'<a class="btn" href="/">Retour à l\'accueil <span class="arr">→</span></a>')
    P["merci.html"] = dict(path="/merci", title=f"Merci | {S['name']}", desc="Votre demande est bien reçue.", body=body, noindex=True)

    conf = f"""<section class="section"><div class="container prose">
  <div class="side"><div class="sticky"><p class="eyebrow">Loi 25</p><h2 class="aside-t">Vos renseignements</h2></div></div>
  <div class="body rv">
    <h3>Responsable</h3>
    <p class="muted">La personne responsable de la protection des renseignements personnels est Mathieu Courtemanche, joignable à <a class="link" href="mailto:{MAIL}">{MAIL}</a> ou au {TEL}.</p>
    <h3>Ce qu'on recueille</h3>
    <p class="muted">Par nos formulaires : nom, prénom, courriel, téléphone, programme et lieu souhaités, et votre message. Rien d'autre n'est demandé.</p>
    <h3>Pourquoi</h3>
    <p class="muted">Pour répondre à votre demande et organiser votre inscription. Si vous cochez la case prévue, pour vous envoyer les dates des prochaines cohortes et nos nouvelles. Vous pouvez retirer ce consentement en tout temps.</p>
    <h3>Où vont vos renseignements</h3>
    <p class="muted">Ils sont transmis à notre logiciel de gestion de la clientèle (HighLevel) et par courriel à notre équipe. Ces fournisseurs peuvent héberger des données à l'extérieur du Québec; on les choisit pour leurs mesures de sécurité.</p>
    <h3>Conservation</h3>
    <p class="muted">On conserve vos renseignements le temps nécessaire au suivi de votre demande et de votre formation, puis on les supprime.</p>
    <h3>Vos droits</h3>
    <p class="muted">Vous pouvez demander l'accès à vos renseignements, leur correction ou leur suppression en écrivant à <a class="link" href="mailto:{MAIL}">{MAIL}</a>. On vous répond dans les 30 jours.</p>
    <h3>Témoins</h3>
    <p class="muted">Ce site n'utilise aucun témoin publicitaire pour l'instant. Si des outils de mesure sont ajoutés, cette page sera mise à jour et votre consentement sera demandé.</p>
    <p class="muted">Dernière mise à jour : 16 décembre 2026.</p>
  </div>
</div></section>"""
    body = phero("Confidentialité", f"Comment {who} recueille, utilise et protège vos renseignements personnels, selon la Loi 25 du Québec.", crumbs([("Confidentialité", None)])) + conf
    P["confidentialite.html"] = dict(path="/confidentialite", title=f"Politique de confidentialité | {S['name']}", desc=f"Politique de confidentialité de {who} : renseignements recueillis, utilisation, conservation et vos droits.", body=body)

    body = phero("Page introuvable", "Cette page n'existe plus ou a changé d'adresse.", "", actions=f'<a class="btn" href="/">Accueil <span class="arr">→</span></a><a class="link" href="{contact_href}">Nous écrire</a>')
    P["404.html"] = dict(path="/404", title=f"Page introuvable | {S['name']}", desc="Page introuvable.", body=body, noindex=True)
    return P

# ---------- Extras CSS / JS ----------
EXTRA_CSS = """
/* ===== Ajouts sites autonomes (domaines/) ===== */
.skip{position:absolute;left:-999px;top:0;z-index:100;background:var(--taupe);color:var(--ink);padding:.6rem 1rem}
.skip:focus{left:1rem;top:1rem}
.wordmark{font-weight:600;font-size:.78rem;letter-spacing:.32em;text-transform:uppercase;color:var(--bone);white-space:nowrap;margin:0}
.foot-brand .wordmark{margin-bottom:1.25rem}
.nav .logo img{height:34px;width:auto}
.hp{position:absolute!important;left:-9999px!important;width:1px;height:1px;overflow:hidden}
.form .check{display:grid;grid-template-columns:auto 1fr;gap:.75rem;align-items:start}
.form .check input{width:1.1rem;height:1.1rem;margin:.2rem 0 0;padding:0;accent-color:var(--taupe)}
.form .check label{font-size:.86rem;font-weight:400;letter-spacing:0;text-transform:none;color:var(--muted);margin:0}
.form-legal{font-size:.8rem;color:var(--muted);margin:0}
.form-msg{margin:0;padding:.9rem 1rem;border:1px solid var(--line);font-size:.92rem}
.form button[disabled]{opacity:.6;cursor:progress}
blockquote.quote{margin:0}
.overlay-menu a.btn{font-weight:600;text-transform:none;letter-spacing:.01em;font-size:.95rem;line-height:1;color:var(--ink);padding:.95rem 1.6rem;border:1px solid var(--taupe)}
.ahero h1{font-size:clamp(2.4rem,4.9vw,5.4rem);hyphens:none;overflow-wrap:normal}
"""

def build_js():
    js = SRC_JS.read_text(encoding="utf-8")
    old = """  const here=location.pathname.split('/').pop()||'index.html';
  document.querySelectorAll('.nav-links a').forEach(a=>{const h=a.getAttribute('href');if(h===here||(h!=='index.html'&&here.startsWith(h.replace('.html',''))))a.setAttribute('aria-current','page');});"""
    new = """  const here=location.pathname.replace(/\\/$/,'')||'/';
  document.querySelectorAll('.nav-links a').forEach(a=>{const h=a.getAttribute('href');if(h&&!h.includes('#')&&h===here)a.setAttribute('aria-current','page');});"""
    assert old in js, "site.js a changé : mettre à jour build_js()"
    js = js.replace(old, new)
    cb = "window.closeBooking=function(){"
    assert cb in js
    js = js.replace(cb, cb + "if(!ov||!bk)return;")
    js += """
// Formulaires : horodatage anti-robot, page d'origine, envoi sans recharger (repli : envoi classique vers /merci)
(function(){
  document.querySelectorAll('form[data-lead]').forEach(f=>{
    const t0=Date.now(), t=f.querySelector('[name=t]');
    const pg=f.querySelector('[name=page]'); if(pg) pg.value=location.pathname+location.search;
    if(location.search.includes('erreur=1')){const m=f.querySelector('.form-msg');m.textContent="L'envoi n'a pas fonctionné. Vérifiez vos coordonnées ou appelez au 514 898-0758.";m.hidden=false;}
    f.addEventListener('submit',async e=>{
      if(t) t.value=Date.now()-t0;
      if(!window.fetch) return;
      e.preventDefault();
      const b=f.querySelector('button[type=submit]'), msg=f.querySelector('.form-msg');
      b.disabled=true;
      try{
        const r=await fetch(f.action,{method:'POST',headers:{'Accept':'application/json'},body:new URLSearchParams(new FormData(f))});
        const d=await r.json().catch(()=>({}));
        if(r.ok&&d.ok){window.dataLayer=window.dataLayer||[];window.dataLayer.push({event:'generate_lead',form_id:f.id});location.href=d.redirect||'/merci';return;}
        msg.textContent=d.error||"L'envoi n'a pas fonctionné. Réessayez ou appelez au 514 898-0758.";msg.hidden=false;
      }catch(err){msg.textContent="L'envoi n'a pas fonctionné. Réessayez ou appelez au 514 898-0758.";msg.hidden=false;}
      b.disabled=false;
    });
  });
})();
"""
    return js

# ---------- Vercel Function ----------
API_JS = r"""// Vercel Function : reçoit les formulaires du site, crée ou met à jour le contact dans HighLevel (GHL)
// et envoie un avis par courriel (Resend). Aucun secret dans le code : tout passe par les variables d'environnement.
//
// Variables (Vercel > Settings > Environment Variables) :
//   GHL_TOKEN        jeton d'intégration privée HighLevel (portée contacts.write)
//   GHL_LOCATION_ID  id du sous-compte Les Barbares
//   SITE_TAG         étiquette ajoutée au contact, ex. « site-lusineacademie » ou « site-mathieucourtemanche »
//   RESEND_API_KEY   clé Resend (facultatif, pour l'avis par courriel)
//   LEAD_FROM        expéditeur vérifié dans Resend, ex. « L'Usine <formulaires@lusineacademiedebarbier.com> »
//   LEAD_TO          destinataire de l'avis, ex. « mathieu@lesbarbares.ca »

const GHL = 'https://services.leadconnectorhq.com';
const MAX = { prenom: 80, nom: 120, courriel: 200, telephone: 40, programme: 120, lieu: 80, horaire: 80, message: 3000, page: 300, formulaire: 60 };

function clean(v, n) { return String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, n || 200); }
function parseBody(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') return Object.fromEntries(new URLSearchParams(req.body));
  return {};
}
function reply(req, res, status, data) {
  const wantsJson = (req.headers.accept || '').includes('application/json');
  if (wantsJson) return res.status(status).json(data);
  if (data.ok) { res.statusCode = 303; res.setHeader('Location', '/merci'); return res.end(); }
  res.statusCode = 303; res.setHeader('Location', (data.back || '/') + '?erreur=1'); return res.end();
}

export default async function handler(req, res) {
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).end(); }
  const b = parseBody(req);

  // Anti-robot : champ piège rempli, ou formulaire rempli en moins de 3 secondes (durée mesurée dans le navigateur)
  if (clean(b.site_web)) return reply(req, res, 200, { ok: true, redirect: '/merci' });
  if (b.t !== undefined && b.t !== '' && Number(b.t) < 3000) return reply(req, res, 200, { ok: true, redirect: '/merci' });

  const f = {};
  for (const k of Object.keys(MAX)) f[k] = clean(b[k], MAX[k]);
  if (!f.prenom && !f.nom && b.nom) f.nom = clean(b.nom, 120);
  // Le formulaire de Mathieu n'a qu'un champ « nom » complet : on le découpe
  if (!f.prenom && f.nom.includes(' ')) { const p = f.nom.split(/\s+/); f.prenom = p.shift(); f.nom = p.join(' '); }
  const marketing = b.consentement_marketing === 'oui';
  let back = (f.page || '/').split('?')[0];
  if (!/^\/(?![\/\\])/.test(back)) back = '/';

  const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.courriel);
  const phoneDigits = f.telephone.replace(/\D/g, '');
  if (!(f.prenom || f.nom) || !emailOk || (f.telephone && phoneDigits.length < 10)) {
    return reply(req, res, 422, { ok: false, back, error: 'Vérifiez votre nom, votre courriel et votre téléphone (10 chiffres).' });
  }

  const tags = [process.env.SITE_TAG || 'site-formulaire', 'formation-presentiel', 'form-' + (f.formulaire || 'contact')];
  if (/intensive|coiffeu/i.test(f.programme)) tags.push('prog-journee-intensive');
  else if (/compl/i.test(f.programme)) tags.push('prog-formation-complete');
  else if (/ligne/i.test(f.programme)) tags.push('prog-en-ligne');
  if (marketing) tags.push('consentement-marketing');

  const resume = [
    `Formulaire : ${f.formulaire} (${req.headers.host || ''}${f.page})`,
    `Nom : ${[f.prenom, f.nom].filter(Boolean).join(' ')}`,
    `Courriel : ${f.courriel}`, `Téléphone : ${f.telephone || 'non fourni'}`,
    f.programme && `Programme : ${f.programme}`, f.lieu && `Lieu : ${f.lieu}`, f.horaire && `Horaire : ${f.horaire}`,
    `Consentement marketing : ${marketing ? 'oui' : 'non'}`, '', f.message || '(aucun message)',
  ].filter(x => x !== false && x !== '').join('\n');

  let saved = false, mailed = false;

  if (process.env.GHL_TOKEN && process.env.GHL_LOCATION_ID) {
    const h = { Authorization: `Bearer ${process.env.GHL_TOKEN}`, Version: '2021-07-28', 'Content-Type': 'application/json', Accept: 'application/json' };
    try {
      const r = await fetch(`${GHL}/contacts/upsert`, { method: 'POST', headers: h, body: JSON.stringify({
        locationId: process.env.GHL_LOCATION_ID, firstName: f.prenom, lastName: f.nom, email: f.courriel,
        phone: phoneDigits ? '+1' + phoneDigits.slice(-10) : undefined, source: req.headers.host || 'site web' }) });
      const d = await r.json().catch(() => ({}));
      const id = d && d.contact && d.contact.id;
      if (r.ok && id) {
        saved = true;
        await Promise.allSettled([
          fetch(`${GHL}/contacts/${id}/tags`, { method: 'POST', headers: h, body: JSON.stringify({ tags }) }),
          fetch(`${GHL}/contacts/${id}/notes`, { method: 'POST', headers: h, body: JSON.stringify({ body: resume }) }),
        ]);
      } else console.error('GHL upsert', r.status, JSON.stringify(d).slice(0, 300));
    } catch (e) { console.error('GHL', e.message); }
  }

  if (process.env.RESEND_API_KEY && process.env.LEAD_TO && process.env.LEAD_FROM) {
    try {
      const r = await fetch('https://api.resend.com/emails', { method: 'POST',
        headers: { Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ from: process.env.LEAD_FROM, to: process.env.LEAD_TO.split(','), reply_to: f.courriel,
          subject: `Nouvelle demande : ${[f.prenom, f.nom].join(' ').trim()}${f.programme ? ' · ' + f.programme : ''}`, text: resume }) });
      mailed = r.ok;
      if (!r.ok) console.error('Resend', r.status, (await r.text()).slice(0, 300));
    } catch (e) { console.error('Resend', e.message); }
  }

  if (!saved && !mailed) {
    return reply(req, res, 502, { ok: false, back, error: "L'envoi n'a pas fonctionné. Appelez-nous au 514 898-0758 ou écrivez à mathieu@lesbarbares.ca." });
  }
  return reply(req, res, 200, { ok: true, redirect: '/merci' });
}
"""

# ---------- Vercel config, robots, sitemap, llms ----------
SEC_HEADERS = [
    {"key": "X-Content-Type-Options", "value": "nosniff"},
    {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
    {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
    {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"},
]

def vercel_json(apex, redirects):
    www = "www." + apex
    r = [{"source": "/:path*", "has": [{"type": "host", "value": apex}], "destination": f"https://{www}/:path*", "permanent": True}]
    for src, dst in redirects:
        r.append({"source": src, "destination": dst, "permanent": True})
    return {
        "$schema": "https://openapi.vercel.sh/vercel.json",
        "cleanUrls": True, "trailingSlash": False,
        "redirects": r,
        "headers": [
            {"source": "/(.*)", "headers": SEC_HEADERS},
            {"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=604800, stale-while-revalidate=86400"}]},
            {"source": "/merci", "headers": [{"key": "X-Robots-Tag", "value": "noindex"}]},
        ],
    }

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot"]

def robots(base):
    lines = ["# Moteurs de recherche et moteurs de réponse IA : bienvenus", "User-agent: *", "Allow: /", "Disallow: /api/", "Disallow: /merci", ""]
    for b in AI_BOTS:
        lines += [f"User-agent: {b}", "Allow: /", ""]
    lines.append(f"Sitemap: {base}/sitemap.xml")
    return "\n".join(lines) + "\n"

def sitemap(base, pages):
    urls = []
    for fname, p in pages.items():
        if p.get("noindex"):
            continue
        loc = base + ("/" if p["path"] == "/" else p["path"])
        pr = "1.0" if p["path"] == "/" else ("0.3" if "confidentialite" in fname else "0.8")
        urls.append(f"  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"

LLMS_USINE = f"""# L'Usine Académie de Barbier

> École privée de barbière et barbier au Québec, fondée par Mathieu Courtemanche et reliée aux salons Les Barbares. Formation complète de 17 semaines sans expérience requise, et journée intensive de 430 $ + taxes pour coiffeuses et coiffeurs d'expérience. Groupes de 4 maximum, plus de 100 diplômes remis.

## Faits clés
- Formation complète : 17 semaines, une séance de 4 h par semaine (dimanche ou lundi, 10 h à 14 h ou 16 h à 20 h), stage de 30 h en salon, examen final de 45 min, attestation, aide à l'emploi. Aucune expérience requise. Prix communiqué sur demande.
- Journée intensive (coiffeuse ou coiffeur d'expérience) : 430 $ + taxes, 13 h à 18 h, coupe homme et dégradé à l'ancienne (2 h), rasage à la lame (2 h), médias sociaux et expérience client (1 h). Marottes, peigne en carbone et lame en bois massif inclus.
- Lieux : Laval (135, boul. Curé-Labelle, Sainte-Rose), Mirabel (17255, chemin Victor, local 105), Mont-Saint-Hilaire (290-B, boul. Sir-Wilfrid-Laurier), Québec (MenzClub, 2875, boul. Laurier, D3-110).
- Contact : {TEL} · {MAIL}
- Fondateur : Mathieu Courtemanche ({MATH}/), barbier depuis 19 ans, formé chez Schorem (Rotterdam).
- Formation en ligne associée : L'atelier du barbier ({EN_LIGNE}), plus de 2 300 élèves.

## Pages
- [Accueil]({USINE}/): vue d'ensemble, lieux, questions fréquentes
- [Formation complète]({USINE}/formation-barbier): programme en 6 étapes, horaires
- [Journée intensive pour coiffeuses et coiffeurs]({USINE}/formation-barbier-coiffeur): déroulement, tarif
- [Formateurs]({USINE}/formateurs): l'équipe de formation
- [Inscription]({USINE}/inscription): formulaire, réponse en 48 h
"""

LLMS_MATH = f"""# Mathieu Courtemanche

> Barbier québécois depuis 19 ans, formé chez Schorem à Rotterdam. Propriétaire des salons Les Barbares (Laval, Mirabel, La Prairie, Mont-Saint-Hilaire), fondateur de L'Usine Académie de Barbier et créateur de la formation en ligne L'atelier du barbier (plus de 2 300 élèves).

## Faits clés
- A coiffé des artistes à Osheaga et au Grand Prix de Montréal.
- Artiste portfolio pour L'Oréal Professionnel, commandité par Wahl.
- Produits : Les Barbares et Barbex Montréal (https://www.barbexmontreal.com/).
- L'Usine Académie de Barbier : plus de 100 diplômes remis, groupes de 4 ({USINE}/).
- Presse : La Presse+, Magazine Summum, Ton Barbier, Montreal.tv, TVA Salut Bonjour.
- Contact : {TEL} · {MAIL} · Instagram @mathcourtemanche

## Pages
- [Profil, formations, médias et contact]({MATH}/)
- [Formation complète de barbier]({USINE}/formation-barbier)
- [Journée intensive pour coiffeuses et coiffeurs]({USINE}/formation-barbier-coiffeur)
- [Salons Les Barbares]({BARB}/)
"""

FAVICON_USINE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#1b1a19"/><text x="32" y="45" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="40" fill="#ecebe7">U</text></svg>'
FAVICON_MATH = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#1b1a19"/><text x="32" y="43" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-weight="800" font-size="28" letter-spacing="1" fill="#ecebe7">MC</text></svg>'

# Redirections des anciennes URL Wix (vérifiées : sitemaps Wix + Wayback Machine, 2026-12-16)
REDIR_USINE = [
    ("/les-t%C3%A9moignages", "/formateurs"),
    ("/les-témoignages", "/formateurs"),
    ("/les-temoignages", "/formateurs"),
    ("/index.html", "/"),
]
REDIR_MATH = [
    ("/copie-de", f"{USINE}/formation-barbier-coiffeur"),
    ("/copie-de-copie-de", f"{USINE}/formation-barbier-coiffeur"),
    ("/e-v-e-n-e-m-e-n-t-s", "/#notorit"),
    ("/index.html", "/"),
]

def write_site(folder, S, pages, redirects, llms, favicon):
    d = OUT / folder
    (d / "api").mkdir(parents=True, exist_ok=True)
    (d / "assets").mkdir(exist_ok=True)
    for fname, p in pages.items():
        (d / fname).write_text(layout(S, path=p["path"], title=p["title"], desc=p["desc"], body=p["body"], graph=p.get("graph"), noindex=p.get("noindex", False)), encoding="utf-8")
    (d / "assets" / "site.css").write_text(SRC_CSS.read_text(encoding="utf-8") + EXTRA_CSS, encoding="utf-8")
    (d / "assets" / "site.js").write_text(build_js(), encoding="utf-8")
    (d / "assets" / "logo-vpourdesign.webp").write_bytes((ROOT / "site" / "assets" / "logo-vpourdesign.webp").read_bytes())
    (d / "api" / "lead.js").write_text(API_JS, encoding="utf-8")
    (d / "package.json").write_text(json.dumps({"name": folder.replace(".", "-"), "private": True, "type": "module", "engines": {"node": ">=18"}}, indent=2) + "\n", encoding="utf-8")
    (d / "vercel.json").write_text(json.dumps(vercel_json(folder, redirects), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (d / "robots.txt").write_text(robots(S["base"]), encoding="utf-8")
    (d / "sitemap.xml").write_text(sitemap(S["base"], pages), encoding="utf-8")
    (d / "llms.txt").write_text(llms, encoding="utf-8")
    (d / "favicon.svg").write_text(favicon, encoding="utf-8")
    print(f"{folder}: {len(pages)} pages")

PAGES_BASE = "/barbares/domaines/apercu"   # GitHub Pages : https://vpourdesign.github.io/barbares/...

def write_preview(folder):
    """Copie d'aperçu pour GitHub Pages : chemins sous /barbares/..., liens en .html,
    noindex, formulaire qui n'envoie rien (mène seulement à la page merci)."""
    import re, shutil
    src = OUT / folder
    dst = OUT / "apercu" / folder
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("api", "vercel.json", "package.json", "robots.txt", "sitemap.xml"))
    base = f"{PAGES_BASE}/{folder}/"
    pages = {f.stem for f in dst.glob("*.html")} - {"index"}
    def fix(m):
        attr, path = m.group(1), m.group(2)
        if path == "/" or path.startswith("/#"):
            return f'{attr}="{base}{path[1:]}"'
        head, sep, rest = re.match(r"/([^?#]*)([?#]?)(.*)", path).groups()
        if head == "api/lead":
            return f'{attr}="{base}merci.html"'
        if head in pages:
            return f'{attr}="{base}{head}.html{sep}{rest}"'
        return f'{attr}="{base}{head}{sep}{rest}"'
    for f in dst.glob("*.html"):
        h = f.read_text(encoding="utf-8")
        h = re.sub(r'(href|src|action)="(/[^"]*)"', fix, h)
        h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', h)
        h = h.replace('method="post"', 'method="get"')
        f.write_text(h, encoding="utf-8")
    js = dst / "assets" / "site.js"
    j = js.read_text(encoding="utf-8")
    j = j.replace("if(!window.fetch) return;\n      e.preventDefault();",
                  f"e.preventDefault(); location.href='{base}merci.html'; return;")
    assert f"{base}merci.html" in j, "remplacement du formulaire d'aperçu introuvable"
    js.write_text(j, encoding="utf-8")
    print(f"aperçu {folder}: https://vpourdesign.github.io{base}")

if __name__ == "__main__":
    write_site("lusineacademiedebarbier.com", USINE_S, usine_pages(), REDIR_USINE, LLMS_USINE, FAVICON_USINE)
    write_site("mathieucourtemanche.com", MATH_S, math_pages(), REDIR_MATH, LLMS_MATH, FAVICON_MATH)
    for f in ("lusineacademiedebarbier.com", "mathieucourtemanche.com"):
        write_preview(f)

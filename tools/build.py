# -*- coding: utf-8 -*-
"""Generates every HTML page of the Tour Onda website into ./site.

    python3 tools/build.py

Text lives in tools/content.py, contact/company details and URLs in tools/site_config.py.
The output in ./site is plain HTML/CSS/JS — it can be deployed as-is (Cloudflare Pages,
any static host) and also edited directly if the generator is not used any more."""
import html, json, os, re, shutil, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_config import *            # noqa
from content import *                # noqa
from icons import icon, WAVE_RULE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
PHOTO_SIZES = json.load(open(os.path.join(ROOT, "tools", "photo_sizes.json")))
ASSET_V = "20261208b"   # bump to force browsers to reload CSS/JS after changes
LANGS = ("en", "es")
OG_LOCALE = {"en": "en_US", "es": "es_ES"}
esc = html.escape
SITEMAP = []           # (path, alternates, noindex)


def url(key, lang):
    return PAGES[MERGED.get(key, key)][lang]


def absu(path):
    return SITE_URL + path


def program_url(cat, lang):
    return url("programs", lang) + "#" + PROGRAM_ANCHORS[cat][lang]


def quote_url(lang, inquiry=None, program=None):
    q = []
    if inquiry: q.append("inquiry=" + inquiry)
    if program: q.append("program=" + urllib.parse.quote_plus(html.unescape(program)))
    return url("home", lang) + ("?" + "&".join(q) if q else "") + "#contact"


def photo(name, alt, sizes="(max-width: 860px) 100vw, 50vw", eager=False, cls=""):
    """Responsive WebP photo: 800 / 1200 / 1600 / 2400px files (only those the original is big enough for)."""
    s = PHOTO_SIZES[name]
    v = f"?v={ASSET_V}"   # photos are cached for 30 days; the version makes replaced photos show up at once
    w800 = min(800, s["w"]); h800 = round(s["h"] * w800 / s["w"])
    parts = [f'/assets/img/photos/{name}-800.webp{v} {w800}w']
    if s["w"] > 1200: parts.append(f'/assets/img/photos/{name}-1200.webp{v} 1200w')
    if s["w"] > 800:  parts.append(f'/assets/img/photos/{name}.webp{v} {min(1600, s["w"])}w')
    if s["w"] > 2400: parts.append(f'/assets/img/photos/{name}-2400.webp{v} 2400w')
    elif s["w"] > 1600: parts.append(f'/assets/img/photos/{name}-2400.webp{v} {s["w"]}w')
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="/assets/img/photos/{name}-800.webp{v}" srcset="{", ".join(parts)}" sizes="{sizes}" '
            f'width="{w800}" height="{h800}" alt="{esc(alt)}" {load}>')


# ---------------------------------------------------------------------------
# Structured data
# ---------------------------------------------------------------------------
ORG_ID = SITE_URL + "/#organization"


def org_schema():
    d = {
        "@type": "TravelAgency", "@id": ORG_ID, "name": "Tour Onda", "alternateName": "TOUR ONDA South Korea DMC",
        "url": SITE_URL + "/", "logo": absu("/assets/img/brand/icon-512.png"), "image": absu("/assets/img/og-en.jpg"),
        "slogan": "Memories on the Waves",
        "description": "Seoul-based South Korea inbound DMC and ground operator providing private tours, group tours, educational travel and corporate MICE programs for overseas travel agencies, schools, companies and private travelers.",
        "email": EMAIL, "telephone": PHONE_E164,
        "address": {"@type": "PostalAddress", "streetAddress": STREET_ADDRESS, "addressLocality": "Seoul", "addressCountry": "KR"},
        "areaServed": {"@type": "Country", "name": "South Korea"},
        "knowsLanguage": ["en", "es", "ko"],
        "founder": {"@type": "Person", "name": "Carlos R. Lee", "alternateName": "Seung-ho Lee"},
        "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "email": EMAIL, "telephone": PHONE_E164,
                         "availableLanguage": ["English", "Spanish", "Korean"]},
    }
    if COMPANY["legal_name"] != "TODO": d["legalName"] = "Tour Onda Co., Ltd."
    return d


def breadcrumb_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": absu(p)} for i, (n, p) in enumerate(items)]}


def ld(objs):
    data = {"@context": "https://schema.org", "@graph": objs}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>"


# ---------------------------------------------------------------------------
# Layout pieces
# ---------------------------------------------------------------------------
def head(lang, title, desc, path, alternates, schema=None, noindex=False):
    t = []
    t.append(f'<!doctype html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">')
    t.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    t.append(f"<title>{esc(title)}</title>")
    t.append(f'<meta name="description" content="{esc(desc)}">')
    t.append('<meta name="robots" content="noindex, follow">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">')
    t.append(f'<link rel="canonical" href="{absu(path)}">')
    if alternates:
        for l in LANGS:
            t.append(f'<link rel="alternate" hreflang="{l}" href="{absu(alternates[l])}">')
        t.append(f'<link rel="alternate" hreflang="x-default" href="{absu(alternates["en"])}">')
    t.append('<meta name="theme-color" content="#0F2D47">')
    t.append('<link rel="icon" href="/favicon.ico" sizes="any">')
    t.append('<link rel="icon" type="image/png" href="/assets/img/brand/icon-192.png">')
    t.append('<link rel="apple-touch-icon" href="/apple-touch-icon.png">')
    t.append('<link rel="manifest" href="/site.webmanifest">')
    t.append('<link rel="preload" href="/assets/fonts/playfair-display-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>')
    t.append('<link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>')
    t.append(f'<link rel="stylesheet" href="/assets/css/site.css?v={ASSET_V}">')
    t.append(f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="Tour Onda">')
    t.append(f'<meta property="og:title" content="{esc(title)}">\n<meta property="og:description" content="{esc(desc)}">')
    t.append(f'<meta property="og:url" content="{absu(path)}">\n<meta property="og:locale" content="{OG_LOCALE[lang]}">')
    if alternates:
        other = "es" if lang == "en" else "en"
        t.append(f'<meta property="og:locale:alternate" content="{OG_LOCALE[other]}">')
    t.append(f'<meta property="og:image" content="{absu("/assets/img/og-" + lang + ".jpg")}">')
    t.append('<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')
    t.append('<meta name="twitter:card" content="summary_large_image">')
    if GA4_ID:
        t.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>')
        t.append(f'<script src="/assets/js/ga-init.js?v={ASSET_V}" data-ga="{GA4_ID}"></script>')
    if schema:
        t.append(ld(schema))
    t.append("</head>")
    return "\n".join(t)


def lang_switch(lang, alternates, cls):
    out = []
    for l in LANGS:
        label = l.upper()
        full = "English" if l == "en" else "Español"
        if l == lang:
            out.append(f'<span aria-current="true" lang="{l}"><span class="sr-only">{full} </span><span aria-hidden="true">{label}</span></span>')
        else:
            href = alternates[l] if alternates else url("home", l)
            out.append(f'<a href="{href}" hreflang="{l}" lang="{l}"><span class="sr-only">{full} </span><span aria-hidden="true">{label}</span></a>')
    sep = '<span class="sep" aria-hidden="true">|</span>' if cls == "lang-switch" else ""
    return f'<div class="{cls}" role="group" aria-label="{UI[lang]["lang_label"]}">' + sep.join(out) + "</div>"


def nav_groups(lang):
    u = UI[lang]
    private = [(SERVICES[k][lang]["menu"], url(k, lang)) for k in SERVICE_GROUPS["private"] if k not in MERGED]
    b2b = [(SERVICES[k][lang]["menu"], url(k, lang)) for k in SERVICE_GROUPS["b2b"]]
    progs = [(PROGRAMS[lang]["cats"][c], program_url(c, lang)) for c in PROGRAMS["order"]]
    return [("private", u["private"], private, None), ("b2b", u["b2b"], b2b, None),
            ("programs", u["programs"], progs, (u["all_programs"], url("programs", lang)))]


def header(lang, current, alternates):
    u = UI[lang]
    groups = nav_groups(lang)
    cur = lambda k: ' aria-current="page"' if current == k else ""
    d = []
    d.append(f'<a class="skip-link" href="#main">{u["skip"]}</a>')
    d.append('<header class="site-header"><div class="container header-inner">')
    d.append(f'<a class="brand" href="{url("home", lang)}" aria-label="Tour Onda — {u["home"]}">'
             '<img src="/assets/img/brand/logo-horizontal.webp" width="223" height="30" alt="Tour Onda"></a>')
    d.append(f'<nav class="main-nav" aria-label="Main"><ul class="nav-list">')
    d.append(f'<li class="nav-item"><a class="nav-link" href="{url("about", lang)}"{cur("about")}>{u["about"]}</a></li>')
    for gid, label, items, extra in groups:
        if len(items) == 1 and not extra:
            d.append(f'<li class="nav-item"><a class="nav-link" href="{items[0][1]}">{label}</a></li>')
            continue
        d.append(f'<li class="nav-item has-dropdown"><button class="nav-toggle" type="button" aria-expanded="false" aria-controls="dd-{gid}">{label}{icon("chevron")}</button>')
        d.append(f'<ul class="dropdown" id="dd-{gid}">')
        for name, href in items:
            d.append(f'<li><a href="{href}">{esc(name)}</a></li>')
        if extra:
            d.append(f'<li><a class="dropdown-all" href="{extra[1]}">{extra[0]} →</a></li>')
        d.append("</ul></li>")
    d.append(f'<li class="nav-item"><a class="nav-link" href="{url("home", lang)}#contact">{u["contact"]}</a></li>')
    d.append("</ul></nav>")
    d.append('<div class="header-actions">')
    d.append(lang_switch(lang, alternates, "lang-switch"))
    d.append(f'<a class="btn btn--gold header-quote" href="{url("home", lang)}#contact">{u["contact_btn"]}</a>')
    d.append(f'<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-panel" aria-label="{u["menu_open"]}" '
             f'data-label-open="{u["menu_open"]}" data-label-close="{u["menu_close"]}">{icon("menu", "icon-open")}{icon("close", "icon-close")}</button>')
    d.append("</div></div></header>")
    # mobile panel
    d.append(f'<div class="mobile-panel" id="mobile-panel" aria-hidden="true"><nav aria-label="Mobile"><ul class="m-nav">')
    d.append(f'<li><a href="{url("home", lang)}">{u["home"]}</a></li>')
    d.append(f'<li><a href="{url("about", lang)}">{u["about"]}</a></li>')
    for gid, label, items, extra in groups:
        if len(items) == 1 and not extra:
            d.append(f'<li><a href="{items[0][1]}">{label}</a></li>')
            continue
        d.append(f'<li><button type="button" aria-expanded="false" aria-controls="m-{gid}">{label}{icon("chevron")}</button>')
        d.append(f'<ul class="m-sub" id="m-{gid}" hidden>')
        for name, href in items:
            d.append(f'<li><a href="{href}">{esc(name)}</a></li>')
        if extra:
            d.append(f'<li><a href="{extra[1]}"><strong>{extra[0]}</strong></a></li>')
        d.append("</ul></li>")
    d.append(f'<li><a href="{url("home", lang)}#contact">{u["contact"]}</a></li>')
    d.append("</ul></nav>")
    d.append('<div class="m-panel-foot">')
    d.append(lang_switch(lang, alternates, "m-lang"))
    d.append(f'<a class="btn btn--gold" href="{url("home", lang)}#contact">{u["contact_btn"]}</a>')
    d.append(f'<p class="m-contact"><a href="mailto:{EMAIL}">{EMAIL}</a></p>')
    d.append("</div></div>")
    return "\n".join(d)


def footer(lang):
    u = UI[lang]
    f = []
    f.append('<footer class="site-footer"><div class="container">')
    # Ver1.1 #6 (2026-12-08): company information moved to the bottom strip in small type, one line per item;
    # the brand column takes the freed space; the e-mail address and Contact Us link were removed from the footer.
    f.append('<div class="footer-grid">')
    f.append(f'<div class="footer-brand"><img src="/assets/img/brand/logo-horizontal-white.webp" width="223" height="30" alt="Tour Onda" loading="lazy">'
             f'<p class="slogan" lang="en">{u["slogan"]}</p><p>{u["footer_blurb"]}</p></div>')
    f.append(f'<section aria-labelledby="f-policies-{lang}"><h2 id="f-policies-{lang}">{u["policies"]}</h2><ul>'
             f'<li><a href="{url("terms", lang)}">{u["terms"]}</a></li>'
             f'<li><a href="{url("privacy", lang)}">{u["privacy"]}</a></li>'
             f'<li><a href="{url("payment", lang)}">{u["payment"]}</a></li></ul></section>')
    f.append(f'<section aria-labelledby="f-work-{lang}"><h2 id="f-work-{lang}">{u["work"]}</h2><ul>'
             f'<li><a href="{url("work", lang)}">{u["work_all"]} →</a></li></ul></section>')
    f.append("</div>")
    f.append(f'<div class="footer-bottom"><section class="footer-company" aria-labelledby="f-company-{lang}"><h2 id="f-company-{lang}" class="sr-only">{u["company_info"]}</h2>'
             f'<ul class="company-lines">' + "".join(f"<li>{esc(x)}</li>" for x in u["company_lines"]) + "</ul></section>"
             f'<p class="copyright">© {YEAR} Tour Onda. {u["rights"]}</p></div>')
    f.append("</div></footer>")
    f.append(f'<script src="/assets/js/site.js?v={ASSET_V}" defer></script>')
    return "\n".join(f)


def page(lang, key, title, desc, body, current=None, schema=None, noindex=False, path=None, alternates="auto"):
    if alternates == "auto":
        alternates = PAGES[key] if key in PAGES else None
    path = path or url(key, lang)
    html_out = "\n".join([head(lang, title, desc, path, alternates, schema, noindex), "<body>",
                          header(lang, current, alternates), f'<main id="main">', body, "</main>", footer(lang), "</body>\n</html>\n"])
    dest = os.path.join(OUT, path.lstrip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.lstrip("/"))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(html_out)
    if lang == "en" or alternates is None:
        SITEMAP.append((path, alternates, noindex))
    elif not noindex:
        SITEMAP.append((path, alternates, noindex))


def breadcrumb(lang, items):
    li = []
    for i, (name, href) in enumerate(items):
        if i == len(items) - 1:
            li.append(f'<li aria-current="page">{esc(name)}</li>')
        else:
            li.append(f'<li><a href="{href}">{esc(name)}</a></li>')
    return f'<nav aria-label="{UI[lang]["breadcrumb"]}"><ol class="breadcrumb">' + "".join(li) + "</ol></nav>"


def section_head(eyebrow, title, text=None, center=False, h="h2", hid=None):
    c = " section-head--center" if center else ""
    i = f' id="{hid}"' if hid else ""
    p = f"<p>{text}</p>" if text else ""
    return f'<div class="section-head{c}"><p class="eyebrow">{eyebrow}</p><{h}{i}>{title}</{h}>{WAVE_RULE}{p}</div>'


def cta_band(lang, inquiry=None, program=None):
    u = UI[lang]
    return (f'<section class="section section--tight"><div class="container"><div class="cta-band">'
            f'<div><h2>{u["cta_title"]}</h2><p>{u["cta_text"]}</p></div>'
            f'<div class="btn-row"><a class="btn btn--gold" href="{quote_url(lang, inquiry, program)}">{u["quote"]}{icon("arrow")}</a></div>'
            f"</div></div></section>")


# ---------------------------------------------------------------------------
# Inquiry form (same field names / Formspree endpoint as the previous site)
# ---------------------------------------------------------------------------
def form_html(lang):
    F = FORM[lang]
    def field(label, inner, full=False, req=False):
        c = " field--full" if full else ""
        r = '<span class="req" aria-hidden="true">*</span>' if req else ""
        return f'<div class="field{c}">{label.replace("{r}", r)}{inner}</div>'
    def inp(name, fid, label, ph="", req=False, typ="text", full=False, dyn=True, auto=""):
        dr = ' data-required="true"' if (req and dyn) else (" required" if req else "")
        a = f' autocomplete="{auto}"' if auto else ""
        if typ == "date":   # always a text field in YYYY-MM-DD; site.js adds the calendar (feedback #7: never the browser-language format)
            ph, typ, a = F["date_ph"], "text", a + ' data-date inputmode="numeric" maxlength="10" pattern="\\d{4}-\\d{2}-\\d{2}"'
        return field(f'<label for="{fid}">{label}{{r}}</label>',
                     f'<input class="input" type="{typ}" id="{fid}" name="{name}" placeholder="{esc(ph)}"{dr}{a}>', full, req)
    def ta(name, fid, label, ph, req=True):
        dr = ' data-required="true"' if req else ""
        return field(f'<label for="{fid}">{label}{{r}}</label>',
                     f'<textarea class="textarea" id="{fid}" name="{name}" placeholder="{esc(ph)}"{dr}></textarea>', True, req)
    def dates(prefix):
        return (inp(f"{prefix}_tour_start_date", f"{prefix}-start", F["start"], req=True, typ="date")
                + inp(f"{prefix}_tour_end_date", f"{prefix}-end", F["end"], req=True, typ="date")
                + f'<label class="check field--full" for="{prefix}-no-date"><input type="checkbox" id="{prefix}-no-date" name="{prefix}_date_not_decided" value="Yes" data-no-date="{prefix}">{F["no_date"]}</label>')
    types = "".join(f'<option value="{k}">{esc(v)}</option>' for k, v in F["types"].items())
    transfers = "".join(f"<option>{esc(t)}</option>" for t in F["transfers"])
    h = []
    h.append(f'<div class="form-card" id="contactFormWrapper">')
    h.append(f'<div class="form-message form-message--success" id="formSuccess" role="status"><span class="fm-icon">{icon("check-circle")}</span>'
             f'<h4>{F["ok_title"]}</h4><p>{F["ok_text"]}</p></div>')
    h.append(f'<form id="inquiryForm" action="{FORMSPREE_ENDPOINT}" method="POST" novalidate '
             f'data-sending="{F["sending"]}" data-send="{F["submit"]}" data-required="{esc(F["required"])}" data-email="{esc(F["email_err"])}" data-end-date="{esc(F["end_err"])}" data-date-format="{esc(F["date_fmt_err"])}" data-date-past="{esc(F["date_past_err"])}" data-calendar="{esc(F["calendar"])}">')
    h.append(f'<input type="hidden" name="_subject" value="{F["subject"]}" data-base="{F["subject"]}">')
    h.append(f'<input type="hidden" name="language" value="{lang.upper()}">')
    h.append('<input type="hidden" name="page_url" value="">')
    h.append('<div class="hp" aria-hidden="true"><label>Leave empty<input class="hp-input" type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></div>')
    h.append('<div id="formBody">')
    h.append(f'<h3>{F["title"]}</h3><p class="form-hint">{F["hint"]}</p>')
    h.append(f'<div class="form-message form-message--error" id="formError" role="alert"><span class="fm-icon">{icon("alert")}</span>'
             f'<div><h4>{F["err_title"]}</h4><p>{F["err_text"]} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div></div>')
    h.append('<div class="form-grid">')
    h.append(inp("name", "f-name", F["name"], F["name_ph"], req=True, dyn=False, auto="name"))
    h.append(inp("company", "f-company", F["company"], F["company_ph"], dyn=False, auto="organization"))
    h.append(inp("email", "f-email", F["email"], F["email_ph"], req=True, typ="email", full=True, dyn=False, auto="email"))
    h.append(field(f'<label for="inquiryType">{F["type"]}{{r}}</label>',
                   f'<select class="select" id="inquiryType" name="inquiry_type" required><option value="">{F["type_ph"]}</option>{types}</select>', True, True))
    h.append("</div>")
    # FIT
    h.append('<div class="dynamic-fields" id="fields-fit"><div class="form-grid">')
    h.append(inp("fit_number_of_guests", "fit-guests", F["guests"], F["guests_ph_fit"], req=True))
    h.append(inp("fit_nationality", "fit-nationality", F["nationality"], F["nat_ph_fit"], req=True))
    h.append(dates("fit"))
    h.append(inp("fit_hotel_preference", "fit-hotel", F["hotel"], F["hotel_ph"], full=True))
    h.append(ta("fit_interests_must_visit_places", "fit-interests", F["interests"], F["interests_ph"]))
    h.append("</div></div>")
    # GROUP
    h.append('<div class="dynamic-fields" id="fields-group"><div class="form-grid">')
    h.append(inp("group_number_of_guests", "group-guests", F["guests"], F["guests_ph_group"], req=True))
    h.append(inp("group_nationality", "group-nationality", F["nationality"], F["nat_ph_group"], req=True))
    h.append(dates("group"))
    h.append(inp("group_age_range", "group-age", F["age"], F["age_ph"]))
    h.append(inp("group_guide_language", "group-guide", F["guide_lang"], F["guide_lang_ph"], req=True))
    h.append(field(f'<label for="group-transfer">{F["transfer"]}{{r}}</label>',
                   f'<select class="select" id="group-transfer" name="group_transfer_service" data-required="true"><option value="">{F["transfer_ph"]}</option>{transfers}</select>', True, True))
    h.append(inp("group_hotel", "group-hotel", F["group_hotel"], F["hotel_ph"]))
    h.append(inp("group_meal_request", "group-meal", F["meal"], F["meal_ph"]))
    h.append(inp("group_special_considerations", "group-special", F["special"], F["special_ph"], full=True))
    h.append(ta("group_interests_must_visit_places", "group-interests", F["interests"], F["group_interests_ph"]))
    h.append("</div></div>")
    # B2B
    h.append('<div class="dynamic-fields" id="fields-b2b"><div class="form-grid">')
    h.append(inp("b2b_company_name", "b2b-company", F["company_name"], F["company_name_ph"], req=True))
    h.append(inp("b2b_country", "b2b-country", F["country"], F["country_ph"]))
    h.append(inp("b2b_website", "b2b-website", F["website"], F["website_ph"], full=True))
    h.append(ta("b2b_message", "b2b-message", F["message"], F["b2b_ph"]))
    h.append("</div></div>")
    # PROGRAM
    h.append('<div class="dynamic-fields" id="fields-program"><div class="form-grid">')
    h.append(inp("program_name", "program-name", F["program_name"], F["program_name_ph"], req=True))
    h.append(inp("program_expected_group_size", "program-size", F["group_size"], F["group_size_ph"]))
    h.append(ta("program_message", "program-message", F["message"], F["program_ph"]))
    h.append("</div></div>")
    # OTHER
    h.append('<div class="dynamic-fields" id="fields-other"><div class="form-grid">')
    h.append(ta("other_message", "other-message", F["message"], F["other_ph"]))
    h.append("</div></div>")
    h.append(f'<button class="btn btn--gold form-submit" type="submit"><span>{F["submit"]}</span>{icon("arrow")}</button>')
    h.append(f'<p class="form-privacy">{F["privacy"]} <a href="{url("privacy", lang)}">{UI[lang]["privacy"]}</a></p>')
    h.append("</div></form></div>")
    return "\n".join(h)


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def build_home(lang):
    H, u = HOME[lang], UI[lang]
    b = []
    # Hero (design brief: keep the current concept — slogan, Korea image, short intro, two buttons)
    b.append('<section class="hero" id="home" aria-labelledby="hero-title"><div class="container"><div class="hero-grid">')
    b.append(f'<div class="hero-text"><p class="eyebrow">{H["eyebrow"]}</p>'
             f'<h1 id="hero-title" lang="en">Memories on<br> the <em>Waves</em></h1>{WAVE_RULE}'
             f'<p class="lead">{H["lead"]}</p><div class="btn-row">'
             f'<a class="btn btn--primary" href="{url("programs", lang)}">{H["explore"]}{icon("arrow")}</a>'
             f'<a class="btn btn--outline" href="#contact">{u["quote"]}{icon("arrow")}</a></div></div>')
    b.append(f'<div class="hero-media">{photo("hero-gyeongbokgung", H["hero_alt"], "(max-width: 860px) 100vw, 60vw", eager=True)}</div>')
    b.append("</div>")
    b.append('<ul class="highlights" role="list">')
    for ic, t1, t2 in H["highlights"]:
        b.append(f'<li class="highlight"><span class="highlight-icon">{icon(ic)}</span><strong>{t1}</strong><span>{t2}</span></li>')
    b.append("</ul></div></section>")
    # About Tour Onda (current site text)
    # Ver1.1 #2: the title sits above both columns (no break inside "Korea inbound travel"), and the two columns start level
    b.append('<section class="section section--white" id="about" aria-labelledby="about-title"><div class="container">')
    b.append(f'<div class="about-head"><p class="eyebrow">{H["about_eyebrow"]}</p><h2 id="about-title" class="about-title">{H["about_title"]}</h2>{WAVE_RULE}</div>')
    b.append(f'<div class="meaning meaning--text"><div><p class="about-lead">{H["about_intro"]}</p><div class="meaning-words">')
    for w, l, d in H["words"]:
        wl = ' lang="ko"' if w == "온다" else ' lang="es"'
        b.append(f'<div class="word"><b{wl}>{w}</b><span>{l}</span><p>{d}</p></div>')
    b.append(f'</div><p>{H["about_belief"]}</p></div><div class="meaning-side"><blockquote lang="en">{H["about_quote"]}</blockquote>')
    b.append("".join(f"<p>{p}</p>" for p in H["about_text"]))
    b.append(f'<a class="link-arrow" href="{url("about", lang)}">{H["about_link"]}{icon("arrow")}</a></div>')
    b.append("</div>")
    b.append(f'<div class="partners-box"><div><h3>{H["partners_title"]}</h3><p>{H["partners_text"]}</p></div><ul class="trust-row" role="list">')
    for ic, t1, t2 in H["checklist"]:
        b.append(f'<li><span class="trust-icon">{icon(ic)}</span><div><strong>{t1}</strong><span>{t2}</span></div></li>')
    b.append("</ul></div></div></section>")
    # Services
    b.append('<section class="section section--ivory" id="services" aria-labelledby="services-title"><div class="container">')
    b.append(section_head(H["services_eyebrow"], H["services_title"], H["services_text"], hid="services-title"))
    b.append('<div class="service-groups">')
    for gkey, gicon, gname, gdesc in (("private", "suitcase", u["private"], H["private_desc"]), ("b2b", "building", u["b2b"], H["b2b_desc"])):
        b.append(f'<div class="service-group"><div class="service-group-head"><span class="group-icon">{icon(gicon)}</span>'
                 f'<div><h3>{gname}</h3><p>{gdesc}</p></div></div><ul class="service-tiles" role="list">')
        for k in SERVICE_GROUPS[gkey]:
            S = SERVICES[k][lang]
            badge = f'<b class="tile-badge">{H["edu_badge"]}</b>' if k == "edu" else ""
            b.append(f'<li><a class="service-tile" href="{url(k, lang)}">{badge}<span class="tile-icon">{icon(SERVICES[k]["icon"])}</span>'
                     f'<strong>{S["menu"]}</strong><span class="tile-desc">{S["tile"]}</span><em>{u["learn_more"]} →</em></a></li>')
        b.append("</ul></div>")
    b.append("</div></div></section>")
    # Key Programs
    b.append('<section class="section section--white" id="programs" aria-labelledby="programs-title"><div class="container">')
    b.append(section_head(H["programs_eyebrow"], H["programs_title"], H["programs_text"], hid="programs-title"))
    b.append('<ul class="program-grid" role="list">')
    for key, name, tag, desc, img, alt in H["key_programs"]:
        href = program_url("kpop", lang) if key == "kpop" else url(key, lang)
        b.append(f'<li><a class="program-card" href="{href}">{photo(img, alt, "(max-width: 720px) 100vw, 50vw")}'
                 f'<div class="program-card-body"><span class="tag">{tag}</span><h3>{name}</h3><p>{desc}</p>'
                 f'<span class="more">{u["view_details"]}{icon("arrow")}</span></div></a></li>')
    b.append("</ul></div></section>")
    # Contact (directly after Key Programs)
    b.append('<section class="section contact" id="contact" aria-labelledby="contact-title"><div class="container"><div class="contact-grid">')
    b.append(f'<div><p class="eyebrow">{H["contact_eyebrow"]}</p><h2 id="contact-title">{H["contact_title"]}</h2>{WAVE_RULE}'
             f'<p class="contact-intro">{H["contact_text"]}</p><ul class="contact-list" role="list">'
             f'<li><span class="ci">{icon("pin")}</span><div><small>{H["c_location"]}</small><span>{H["c_location_v"]}</span></div></li>'
             f'<li><span class="ci">{icon("mail")}</span><div><small>{H["c_email"]}</small><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>'
             f'<li><span class="ci">{icon("whatsapp")}</span><div><small>{H["c_whatsapp"]}</small><a href="{WHATSAPP_URL}" target="_blank" rel="noopener">{PHONE_DISPLAY}</a></div></li>'
             f'<li><span class="ci">{icon("language")}</span><div><small>{H["c_languages"]}</small><span>{H["c_languages_v"]}</span></div></li>'
             f'</ul><p class="contact-note">{H["contact_note"]}</p></div>')
    b.append(form_html(lang))
    b.append("</div></div></section>")
    web = {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": "Tour Onda",
           "inLanguage": ["en", "es"], "publisher": {"@id": ORG_ID}}
    pg = {"@type": "WebPage", "@id": absu(url("home", lang)) + "#webpage", "url": absu(url("home", lang)), "name": H["meta_title"],
          "description": H["meta_desc"], "inLanguage": lang, "isPartOf": {"@id": SITE_URL + "/#website"}, "about": {"@id": ORG_ID}}
    page(lang, "home", H["meta_title"], H["meta_desc"], "\n".join(b), current="home", schema=[org_schema(), web, pg])


def _cards(items, cls="card-grid", cols=None):
    n = len(items)
    if cols is None:
        cols = " card-grid--4" if n in (4, 8) else (" card-grid--2" if n == 2 else "")
    return (f'<ul class="{cls}{cols}" role="list">' + "".join(
        f'<li class="info-card"><span class="ic">{icon(ic)}</span><h3>{t}</h3><p>{d}</p></li>' for ic, t, d in items) + "</ul>")


def render_block(block, lang, white):
    """Service-page building blocks. Returns (html, uses_background)."""
    kind = block[0]
    bg = "section--white" if white else ""
    if kind == "facts":
        items = FACTS[lang]
        return ('<section class="section section--tight facts-band"><div class="container"><ul class="trust-row" role="list">' +
                "".join(f'<li><span class="trust-icon">{icon(ic)}</span><div><strong>{t}</strong><span>{d}</span></div></li>' for ic, t, d in items) +
                "</ul></div></section>"), False
    if kind == "note":
        _, t, d = block
        return (f'<section class="section section--tight {bg}"><div class="container"><div class="note-box"><h3>{t}</h3><p>{d}</p></div></div></section>'), False
    if kind == "tiers":
        ey, title, text, foot = TIERS["text"][lang]
        cards = "".join(f'<li class="tier{" tier--featured" if i == 1 else ""}"><span class="stars" aria-hidden="true">{st}</span><h3>{n}</h3><p class="tier-sub">{sub}</p>'
                        f'<ul class="check-list" role="list">' + "".join(f"<li>{icon('check')}<span>{x}</span></li>" for x in lst) + "</ul></li>"
                        for i, (st, n, sub, lst) in enumerate(TIERS["items"][lang]))
        return (f'<section class="section {bg}"><div class="container">{section_head(ey, title, text)}<ul class="tiers" role="list">{cards}</ul>'
                f'<p class="note" style="margin-top:20px">{foot}</p></div></section>'), True
    _, ey, title, text = block[:4]
    head_html = section_head(ey, title, text or None)
    if kind == "cards":
        items = block[4]
        if isinstance(items, str):
            items = SHARED_BLOCKS[items][lang]
        return f'<section class="section {bg}"><div class="container">{head_html}{_cards(items)}</div></section>', True
    if kind == "checks":
        items, extra = block[4], block[5]
        side = f'<div class="note-box"><h3>{extra[0]}</h3><p>{extra[1]}</p></div>' if extra else ""
        lst = '<ul class="check-list check-list--2" role="list">' + "".join(f"<li>{icon('check')}<span>{x}</span></li>" for x in items) + "</ul>"
        return (f'<section class="section {bg}"><div class="container">{head_html}<div class="split">{lst}{side}</div></div></section>'), True
    if kind == "steps":
        items = block[4]
        return (f'<section class="section {bg}"><div class="container">{head_html}<ol class="steps steps--{len(items)}">' +
                "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in items) + "</ol></div></section>"), True
    if kind == "gallery":
        items = block[4]
        return (f'<section class="section {bg}"><div class="container">{head_html}<ul class="gallery" role="list">' +
                "".join(f'<li class="gallery-item"><div class="gallery-media">{photo(img, t, "(max-width: 720px) 100vw, 50vw")}</div>'
                        f'<h3>{t}</h3><p>{d}</p></li>' for img, t, d in items) + "</ul></div></section>"), True
    if kind == "quotes":
        items = block[4]
        return (f'<section class="section {bg}"><div class="container">{head_html}<ul class="quotes" role="list">' +
                "".join(f"<li>“{q}”</li>" for q in items) + "</ul></div></section>"), True
    raise ValueError(kind)


def build_service(key, lang):
    S, u = SERVICES[key][lang], UI[lang]
    meta = SERVICES[key]
    group_label = u["private"] if meta["group"] == "private" else u["b2b"]
    crumbs = [(u["home"], url("home", lang)), (group_label, url("home", lang) + "#services"), (S["menu"], url(key, lang))]
    b = []
    b.append('<section class="page-hero"><div class="container"><div class="page-hero-grid"><div>')
    b.append(breadcrumb(lang, crumbs))
    b.append(f'<p class="eyebrow">{group_label} · {S["eyebrow"]}</p><h1>{S["menu"]}</h1><p class="lead">{S["lead"]}</p>')
    b.append('<ul class="tags" role="list">' + "".join(f"<li>{esc(t)}</li>" for t in S["tags"]) + "</ul></div>")
    b.append(f'<div class="page-hero-media">{photo(meta["image"], S["alt"], "(max-width: 860px) 100vw, 45vw", eager=True)}</div>')
    b.append("</div></div></section>")
    white = True
    prev = None
    for block in S["blocks"]:
        if block[0] == "note" and prev == "steps":
            # feedback #30-1: the Important Note sits directly under the steps, inside the same section
            note = f'<div class="note-box note-box--after-steps"><h3>{block[1]}</h3><p>{block[2]}</p></div>'
            i = b[-1].rfind("</div></section>")
            b[-1] = b[-1][:i] + note + b[-1][i:]
            prev = "note"
            continue
        h, uses_bg = render_block(block, lang, white)
        b.append(h)
        prev = block[0]
        if uses_bg:
            white = not white
    svc = {"@type": "Service", "name": S["menu"], "description": S["meta_desc"], "provider": {"@id": ORG_ID},
           "areaServed": {"@type": "Country", "name": "South Korea"}, "serviceType": S["menu"], "url": absu(url(key, lang)), "inLanguage": lang}
    schema = [svc, breadcrumb_schema([(n, h.split("#")[0] or "/") for n, h in crumbs]), org_schema()]
    page(lang, key, S["meta_title"], S["meta_desc"], "\n".join(b), current=key, schema=schema)


def _focus(img_html, name):
    pos = PROGRAMS.get("photo_focus", {}).get(name)
    return img_html.replace("<img ", f'<img style="object-position:{pos}" ', 1) if pos else img_html


def build_programs(lang):
    """Programs page — "Programs Collection 리뉴얼 작업 지시" (2026-11-30).
    Every program is one wide card, stacked down the page:
    label (NN / CATEGORY) → title → short text → [host approval note] → hashtags → photo gallery → Ask button.
    Photos come from PROGRAMS["gallery"] in content.py: add a name to the list and it joins the slideshow."""
    P, u = PROGRAMS[lang], UI[lang]
    li = 0 if lang == "en" else 1
    crumbs = [(u["home"], url("home", lang)), (P["title"], url("programs", lang))]
    b = []
    b.append(f'<section class="page-hero page-hero--simple"><div class="container">{breadcrumb(lang, crumbs)}'
             f'<p class="eyebrow">{P["eyebrow"]}</p><h1>{P["title"]}</h1><p class="lead">{P["lead"]}</p>'
             f'<p style="max-width:760px;color:var(--muted)"><strong style="color:var(--navy)">{P["how_title"]}</strong> {P["how_text"]}</p></div></section>')
    b.append(f'<nav class="chip-nav" aria-label="{P["nav_label"]}"><div class="container"><ul>')
    for c in PROGRAMS["order"]:
        b.append(f'<li><a href="#{PROGRAM_ANCHORS[c][lang]}">{P["cats"][c]}</a></li>')
    b.append("</ul></div></nav>")
    items_schema = []
    n = 0
    for ci, c in enumerate(PROGRAMS["order"]):
        aid = PROGRAM_ANCHORS[c][lang]
        b.append(f'<section class="section program-cat" id="{aid}" aria-label="{esc(P["cats"][c])}"><div class="container program-list">')
        for pk in PROGRAMS["cat_items"][c]:
            n += 1
            name = P["items"][pk][0]
            imgs = PROGRAMS["gallery"].get(pk) or [PROGRAMS["images"][pk]]
            tags = "".join(f"<li>{esc(t)}</li>" for t in PROGRAMS["tags"][pk][lang])
            note = f'<p class="pcard-note">{P["approval"]}</p>' if pk in PROGRAMS["approval"] else ""
            b.append(f'<article class="pcard" id="{aid}-{pk}" aria-labelledby="{aid}-{pk}-t">'
                     f'<p class="pcard-label"><span>{n:02d}</span> / {esc(P["cats"][c])}</p>'
                     f'<h2 class="pcard-title" id="{aid}-{pk}-t">{name}</h2>'
                     f'<p class="pcard-text">{P["short"][pk]}</p>{note}'
                     f'<ul class="hashtags" role="list">{tags}</ul>')
            many = len(imgs) > 1
            b.append(f'<div class="pgallery" data-gallery{" data-many" if many else ""}'
                     + (f' role="region" aria-roledescription="carousel" aria-label="{esc(name)} — {P["photo"]}"' if many else "") + '>'
                     '<div class="pgallery-frame"><ul class="pgallery-track" role="list">')
            for i, img in enumerate(imgs):
                alt = PROGRAMS["photo_alt"].get(img, (name, name))[li]
                eager = n == 1 and i == 0
                lab = f' aria-roledescription="slide" aria-label="{i + 1} / {len(imgs)}"' if many else ""
                b.append(f'<li class="pgallery-slide"{lab}{" hidden" if i else ""}>'
                         f'{_focus(photo(img, alt, "(max-width: 1240px) 100vw, 1160px", eager=eager), img)}'
                         f'<span class="pgallery-fallback" aria-hidden="true">Tour Onda</span></li>')
            b.append("</ul>")
            if many:
                b.append(f'<button class="pgallery-btn pgallery-prev" type="button" aria-label="{P["prev"]}">{icon("chevron")}</button>'
                         f'<button class="pgallery-btn pgallery-next" type="button" aria-label="{P["next"]}">{icon("chevron")}</button>')
            b.append("</div>")
            if many:
                b.append('<div class="pgallery-dots" role="group" aria-label="' + esc(name) + '">' +
                         "".join(f'<button type="button" aria-label="{P["photo"]} {i + 1} / {len(imgs)}"{" aria-current=\"true\"" if i == 0 else ""}></button>'
                                 for i in range(len(imgs))) + "</div>")
            b.append("</div>")
            b.append(f'<p class="pcard-cta"><a class="btn btn--outline" href="{esc(quote_url(lang, "program", name))}">{u["ask_program"]}{icon("arrow")}</a></p></article>')
            items_schema.append({"@type": "ListItem", "position": n, "name": html.unescape(name),
                                 "url": absu(url("programs", lang)) + "#" + aid + "-" + pk})
        b.append("</div></section>")
    schema = [{"@type": "ItemList", "name": P["title"], "itemListElement": items_schema},
              breadcrumb_schema([(n_, h) for n_, h in crumbs]), org_schema()]
    page(lang, "programs", P["meta_title"], P["meta_desc"], "\n".join(b), current="programs", schema=schema)


def build_about(lang):
    """About page (2026-11-30 feedback #8-#13): brand story first, then Ground Service, Services (4 x 2),
    Overseas Partners and How we work."""
    A, u = ABOUT[lang], UI[lang]
    crumbs = [(u["home"], url("home", lang)), (A["title"], url("about", lang))]
    b = []
    # 1. title + the name story (photo, buttons and the "at a glance" cards removed)
    b.append(f'<section class="page-hero about-hero"><div class="container">{breadcrumb(lang, crumbs)}<div class="page-hero-grid">')
    b.append(f'<div><p class="eyebrow">{A["eyebrow"]}</p><h1>{A["title"]}</h1>'
             f'<p class="lead">{A["lead"]}</p><p style="color:var(--muted)">{A["lead2"]}</p></div>')
    story_h = A["story_title"].replace("Tour Onda", '<span class="nowrap">Tour Onda</span>')   # Ver1.1 #4: never split the name
    b.append(f'<div class="about-name"><h2>{story_h}</h2>{WAVE_RULE}<p>{A["story_text"]}</p><div class="meaning-words">')
    for w, l, d in A["words"]:
        wl = ' lang="ko"' if w == "온다" else ' lang="es"'
        b.append(f'<div class="word" style="background:#fff"><b{wl}>{w}</b><span>{l}</span><p>{d}</p></div>')
    b.append('</div><p class="slogan-line" lang="en">Memories on the Waves</p></div></div></div></section>')
    # 2. Ground Service (moved up)
    b.append(f'<section class="section section--white"><div class="container">{section_head(A["do_eyebrow"], A["do_title"], A["do_text"])}{_cards(A["do"])}</div></section>')
    # 3. Services: the four solutions + the four brand values, 4 x 2
    b.append(f'<section class="section"><div class="container">{section_head(A["sol_eyebrow"], A["sol_title"], A["sol_text"])}'
             f'{_cards(list(A["sol"]) + list(A["values"]))}'
             f'<div class="note-box" style="margin-top:20px"><h3>{A["sol_note"][0]}</h3><p>{A["sol_note"][1]}</p></div></div></section>')
    # 4. Overseas Partners (owner's example layout)
    ot, osub, chips, cards = A["overseas"]
    b.append(f'<section class="section section--white overseas"><div class="container"><div class="overseas-top"><div>'
             f'<p class="eyebrow">{ot}</p><h2>{ot}</h2><p class="overseas-sub">{osub}</p>{WAVE_RULE}<ul class="chips" role="list">' +
             "".join(f"<li>{icon(ic)}<span>{t}</span></li>" for ic, t in chips) + "</ul></div>"
             '<div class="overseas-map"><img src="/assets/img/world-map.svg" width="900" height="460" alt="" loading="lazy"></div></div>'
             '<ul class="overseas-cards" role="list">' +
             "".join(f'<li><div class="oc-head"><span class="oc-icon">{icon(ic)}</span><h3>{t}</h3></div><p>{d}</p>'
                     f'<div class="oc-media">{photo(img, t, "(max-width: 860px) 100vw, 33vw")}</div></li>' for ic, t, d, img in cards) +
             "</ul></div></section>")
    # 5. How we work
    b.append(f'<section class="section"><div class="container">{section_head(A["work_eyebrow"], A["work_title"])}<ol class="steps steps--6">' +
             "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in HOME[lang]["steps"]) + "</ol>"
             f'<div class="split" style="margin-top:24px"><div class="note-box"><h3>{A["first"][0]}</h3><p>{A["first"][1]}</p></div>'
             f'<div class="note-box"><h3>{A["op_note"][0]}</h3><p>{A["op_note"][1]}</p></div></div></div></section>')
    schema = [{"@type": "AboutPage", "url": absu(url("about", lang)), "name": A["title"], "inLanguage": lang, "about": {"@id": ORG_ID}},
              breadcrumb_schema(crumbs), org_schema()]
    page(lang, "about", A["meta_title"], A["meta_desc"], "\n".join(b), current="about", schema=schema)


def build_resources(lang):
    R, u = RESOURCES[lang], UI[lang]
    crumbs = [(u["home"], url("home", lang)), (R["title"], url("resources", lang))]
    b = []
    note = f' <em>{R["lang_note"]}</em>' if R["lang_note"] else ""
    b.append(f'<section class="page-hero page-hero--simple"><div class="container">{breadcrumb(lang, crumbs)}'
             f'<p class="eyebrow">{R["eyebrow"]}</p><h1>{R["title"]}</h1><p class="lead">{R["lead"]}{note}</p></div></section>')
    b.append('<section class="section section--white"><div class="container"><ul class="doc-list" role="list">')
    for d in DOCUMENTS:
        t, desc = R["docs"][d["key"]]
        b.append(f'<li class="doc"><span class="doc-icon">{icon("file")}</span><div><h2 style="font-family:var(--serif);font-weight:500;font-size:1.3125rem;margin:0 0 4px">{t}</h2><p>{desc}</p></div>'
                 f'<div class="btn-row"><a class="btn btn--outline btn--sm" href="{d["html"]}">{icon("eye")}{R["view"]}</a>'
                 f'<a class="btn btn--primary btn--sm" href="{d["pdf"]}" download>{icon("download")}{R["pdf"]}</a></div></li>')
    b.append("</ul></div></section>")
    b.append(cta_band(lang))
    page(lang, "resources", R["meta_title"], R["meta_desc"], "\n".join(b), schema=[breadcrumb_schema(crumbs), org_schema()])


def build_work(lang):
    """Careers & Opportunities (2026-11-30 feedback #39) — owner's Korean text on both language versions."""
    W, K, u = WORK[lang], WORK["ko"], UI[lang]
    crumbs = [(u["home"], url("home", lang)), (W["title"], url("work", lang))]
    b = []
    b.append(f'<section class="page-hero page-hero--simple"><div class="container">{breadcrumb(lang, crumbs)}'
             f'<p class="eyebrow">{W["eyebrow"]}</p><h1>{W["title"]}</h1><p class="lead" lang="ko">{K["lead"]}</p></div></section>')
    b.append('<section class="section section--tight section--white"><div class="container"><ul class="card-grid card-grid--4" role="list">' +
             "".join(f'<li class="info-card role-card"><span class="ic">{icon(ic)}</span><h2>{t}</h2></li>' for ic, t in K["roles"]) +
             "</ul></div></section>")
    # Ver1.1 #7 (2026-12-08): values as a 3 x 2 card grid across the page, How to Apply as a full-width box below
    b.append(f'<section class="section section--tight" lang="ko"><div class="container"><div class="section-head values-head"><h2 class="h2-sm">{K["values_title"]}</h2>{WAVE_RULE}</div>'
             '<ul class="value-grid" role="list">' + "".join(f"<li><strong>{t}</strong><span>{d}</span></li>" for t, d in K["values"]) + "</ul>"
             f'<p class="values-note">{K["values_note"]}</p>'
             f'<div class="note-box apply-box"><h2 class="h2-sm">{K["how_title"]}</h2>' + "".join(f"<p>{x}</p>" for x in K["how"]) +
             f'<p class="apply-mail"><strong>{K["email_label"]}:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p></div></div></section>')
    page(lang, "work", W["meta_title"], W["meta_desc"], "\n".join(b), schema=[breadcrumb_schema(crumbs), org_schema()])


POLICY_DIR = os.path.join(ROOT, "tools", "policies")
PLACEHOLDER = re.compile(r"\[(To be confirmed|Por confirmar|Confirm|Confirmar|Official [^\]]+|Correo [^\]]+|Número [^\]]+)\]")


def _inline(t):
    t = esc(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"(?<![\"'>=])(https?://[^\s<]+)", r'<a href="\1">\1</a>', t)
    return PLACEHOLDER.sub(lambda m: f'<mark class="tbc">[{m.group(1)}]</mark>', t)


def render_policy_md(text):
    """Small Markdown subset for policy pages: # title, ## headings, paragraphs, - lists, 1. lists,
    | tables, > notes, **bold**, [links](url). Returns (title or None, html)."""
    out, lst, table, title = [], [], [], None
    kind = ["ul"]
    def flush():
        if lst:
            out.append(f"<{kind[0]}>" + "".join(f"<li>{_inline(x)}</li>" for x in lst) + f"</{kind[0]}>"); lst.clear()
        if table:
            head, rows = table[0], table[1:]
            out.append('<div class="table-wrap"><table class="policy-table"><thead><tr>' + "".join(f"<th scope=\"col\">{_inline(c)}</th>" for c in head) +
                       "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")
            table.clear()
    for line in text.splitlines():
        line = line.rstrip()
        m_ol = re.match(r"^\d+\.\s+(.*)", line)
        if line.startswith("- ") or m_ol:
            t = "ol" if m_ol else "ul"
            if table or (lst and kind[0] != t): flush()
            kind[0] = t
            lst.append(m_ol.group(1) if m_ol else line[2:]); continue
        if line.startswith("|"):
            if lst: flush()
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):   # Markdown header separator |---|---|
                continue
            table.append(cells); continue
        flush()
        if not line.strip():
            continue
        if line.strip() == "---":
            out.append("<hr>")
        elif line.startswith("# ") and title is None:
            title = line[2:].strip()
        elif line.startswith("### "):
            flush(); out.append(f"<h3>{_inline(line[4:].strip())}</h3>")
        elif line.startswith("## "):
            out.append(f"<h2>{_inline(line[3:])}</h2>")
        elif line.startswith("> "):
            out.append(f'<p class="policy-note">{_inline(line[2:])}</p>')
        else:
            out.append(f"<p>{_inline(line)}</p>")
    flush()
    return title, "\n".join(out)


def build_policy(key, lang):
    title, desc = POLICIES[key][lang]
    u = UI[lang]
    crumbs = [(u["home"], url("home", lang)), (title, url(key, lang))]
    md = os.path.join(POLICY_DIR, f"{key}.{lang}.md")
    if os.path.exists(md):
        doc_title, body = render_policy_md(open(md, encoding="utf-8").read())
        eyebrow = f'<p class="eyebrow">{title}</p>' if doc_title and doc_title.lower() != title.lower() else ""
        h1 = doc_title or title
        b = (f'<section class="page-hero page-hero--simple"><div class="container">{breadcrumb(lang, crumbs)}{eyebrow}<h1>{h1}</h1></div></section>'
             f'<section class="section section--white section--policy"><div class="container"><article class="prose policy">{body}</article></div></section>')
        # Draft policies keep "noindex" while any [To be confirmed] placeholder remains
        noindex = bool(PLACEHOLDER.search(open(md, encoding="utf-8").read()))
    else:
        b = (f'<section class="page-hero page-hero--simple"><div class="container">{breadcrumb(lang, crumbs)}<h1>{title}</h1></div></section>'
             f'<section class="section section--white"><div class="container prose"><p class="pending">{POLICY_PENDING[lang]} '
             f'<a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div></section>')
        noindex = True
    page_title = f"{doc_title} | Tour Onda" if os.path.exists(md) and doc_title else f"{title} | Tour Onda"
    page(lang, key, page_title, desc, b, noindex=noindex)


def build_404():
    t, d, back = NOT_FOUND["en"]
    t2, d2, back2 = NOT_FOUND["es"]
    b = (f'<section class="section notfound"><div class="container"><p class="eyebrow">404</p><h1>{t}</h1><p class="lead">{d}</p>'
         f'<div class="btn-row" style="justify-content:center"><a class="btn btn--primary" href="/">{back}</a>'
         f'<a class="btn btn--outline" href="/programs/">{UI["en"]["programs"]}</a>'
         f'<a class="btn btn--outline" href="/#contact">{UI["en"]["contact"]}</a></div>'
         f'<p style="margin-top:28px" lang="es">{t2} — <a href="/es/">{back2}</a></p></div></section>')
    page("en", "404", "Page not found | Tour Onda", d, b, noindex=True, path="/404.html", alternates=None)


# ---------------------------------------------------------------------------
# SEO files
# ---------------------------------------------------------------------------
def build_seo_files():
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    seen = set()
    for path, alts, noindex in SITEMAP:
        if noindex or path in seen: continue
        seen.add(path)
        sm.append(f"  <url><loc>{absu(path)}</loc>")
        if alts:
            for l in LANGS:
                sm.append(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{absu(alts[l])}"/>')
            sm.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{absu(alts["en"])}"/>')
        sm.append("  </url>")
    for d in (DOCUMENTS if BROCHURES else []):
        sm.append(f"  <url><loc>{absu(d['html'])}</loc></url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    manifest = {"name": "Tour Onda", "short_name": "Tour Onda", "start_url": "/", "display": "browser",
                "background_color": "#FAF7F1", "theme_color": "#0F2D47",
                "icons": [{"src": "/assets/img/brand/icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "/assets/img/brand/icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    json.dump(manifest, open(os.path.join(OUT, "site.webmanifest"), "w"), indent=1)
    # llms.txt — plain summary for AI search engines
    L = [f"# Tour Onda", "", "> Seoul-based South Korea inbound DMC (destination management company) and ground operator. "
         "Private tours, group tours, educational travel and corporate & MICE programs for overseas travel agencies, schools, "
         "companies and private travelers. English, Spanish and Korean communication.", "",
         f"- Website: {SITE_URL}/ (English), {SITE_URL}/es/ (Español)", f"- Email: {EMAIL}", f"- Phone / WhatsApp: {PHONE_DISPLAY}",
         "- Location: Seoul, Republic of Korea", "", "## Services"]
    for k in ("tailor", "group", "edu", "mice"):
        L.append(f"- [{SERVICES[k]['en']['menu']}]({absu(url(k, 'en'))}): {SERVICES[k]['en']['meta_desc']}")
    L += ["", "## Programs", f"- [Programs]({absu(url('programs', 'en'))}): " + ", ".join(PROGRAMS["en"]["items"][k][0] for c in PROGRAMS["order"] for k in PROGRAMS["cat_items"][c]),
          "", "## About", f"- [About Tour Onda]({absu(url('about', 'en'))})"] + ([f"- [Brochures & downloads]({absu(url('resources', 'en'))})"] if BROCHURES else []) + [
          "", "## Español", f"- [Inicio]({absu('/es/')})", f"- [Viajes educativos a Corea del Sur]({absu(url('edu', 'es'))})",
          f"- [Tours de grupo y operador receptivo]({absu(url('group', 'es'))})", ""]
    open(os.path.join(OUT, "llms.txt"), "w").write("\n".join(L))


def add_owner_photos():
    """Photos the owner uploaded to program-photos/ go to the end of each program's slideshow (tools/owner_photos.py)."""
    import owner_photos
    photos, gallery = owner_photos.run()
    PHOTO_SIZES.update(photos)
    for key, names in gallery.items():
        base = PROGRAMS["gallery"].get(key) or [PROGRAMS["images"][key]]
        PROGRAMS["gallery"][key] = base + names


def main():
    add_owner_photos()
    for lang in LANGS:
        build_home(lang)
        build_about(lang)
        for k in SERVICES:
            if k not in MERGED:
                build_service(k, lang)
        build_programs(lang)
        if BROCHURES:
            build_resources(lang)
        build_work(lang)
        for k in POLICIES:
            build_policy(k, lang)
    build_404()
    build_seo_files()
    print(f"Built {len(SITEMAP)} pages into {OUT}")


if __name__ == "__main__":
    main()

"""Copies the 5 brochure pages from legacy-src/ into site/ (same URLs as the old site)
and adapts them to the new site: links to the new home page / inquiry form, canonical URL,
and a "PDF" download button in the brochure header.  Run: python3 tools/legacy_docs.py
Edit the brochure content in legacy-src/*.html, then re-run this script and tools/make_pdfs.js."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_config import SITE_URL, DOCUMENTS, BROCHURES
if not BROCHURES:
    print("Brochures are switched off (site_config.BROCHURES = False) - nothing to copy.")
    raise SystemExit(0)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "legacy-src"), os.path.join(ROOT, "site")
EXTRA_CSS = """<style>
.brochure-pdf-link{background:transparent!important;border:1px solid rgba(213,169,67,.75)!important;color:#D5A943!important;margin-left:auto}
.brochure-pdf-link:hover{background:rgba(213,169,67,.12)!important}
.brochure-pdf-link + .brochure-contact-link{margin-left:8px}
@media print{.brochure-pdf-link{display:none!important}}
</style>"""
for d in DOCUMENTS:
    name = d["html"].lstrip("/") + ".html"
    s = open(os.path.join(SRC, name), encoding="utf-8").read()
    s = re.sub(r'href="index\.html\?([^"#]*)#contact"', r'href="/?\1#contact"', s)
    s = s.replace('href="index.html#contact"', 'href="/#contact"').replace('href="index.html"', 'href="/"')
    s = s.replace('>Agency</a>', '>Visit</a>')
    for o in DOCUMENTS:   # brochure-to-brochure links: use the clean URLs served by Cloudflare Pages
        s = s.replace(f'href="{o["html"].lstrip("/")}.html"', f'href="{o["html"]}"')
    if 'rel="canonical"' not in s:
        s = s.replace("</title>", f'</title>\n<link rel="canonical" href="{SITE_URL}{d["html"]}">', 1)
    s = s.replace("</head>", EXTRA_CSS + "\n</head>", 1)
    s = s.replace('<a class="brochure-contact-link"',
                  f'<a class="brochure-contact-link brochure-pdf-link" href="{d["pdf"]}" download>PDF ↓</a>\n  <a class="brochure-contact-link"', 1)
    # inline <script> blocks -> /assets/js/brochure-<name>.js (Content-Security-Policy forbids inline scripts)
    scripts = []
    def _ext(m):
        scripts.append(m.group(1))
        js = f"/assets/js/brochure-{d['html'].lstrip('/')}" + ("" if len(scripts) == 1 else f"-{len(scripts)}") + ".js"
        open(os.path.join(OUT, js.lstrip("/")), "w", encoding="utf-8").write(m.group(1).strip() + "\n")
        ver = __import__("hashlib").md5(m.group(1).encode()).hexdigest()[:8]
        return f'<script src="{js}?v={ver}"></script>'
    s = re.sub(r'<script>(.*?)</script>', _ext, s, flags=re.S)
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(s)
    print("updated", name)

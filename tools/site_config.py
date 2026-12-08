"""Site-wide settings: domain, contact details, company registration info, URLs.
Change a value here, run `python3 tools/build.py`, and every page is updated."""

SITE_URL = "https://touronda.com"          # canonical domain (no trailing slash)
FORMSPREE_ENDPOINT = "https://formspree.io/f/mvznyppp"
EMAIL = "founder@touronda.com"
PHONE_DISPLAY = "+82 10 8720 9510"         # from the official business card / letterhead
PHONE_E164 = "+821087209510"
WHATSAPP_URL = "https://wa.me/821087209510"
GA4_ID = ""                                 # e.g. "G-XXXXXXXXXX" — leave empty to disable Google Analytics
YEAR = 2026

# Footer "Company Information". Values marked TODO are shown as "To be provided"
# until the owner sends the official details.
COMPANY = {
    # Source: 관광사업등록증 제2026-000016호 (서울특별시 광진구청장, 2026-07-16)
    "legal_name": "Tour Onda Co., Ltd. (주식회사 투어온다)",   # 법인명
    "representative": "Carlos R. Lee / Seung-ho Lee",           # 대표자 이승호 — as written in the owner's brochures
    "address": {"en": "B1, 64 Gingorang-ro 14-gil, Gwangjin-gu, Seoul, Republic of Korea",
                "es": "B1, 64 Gingorang-ro 14-gil, Gwangjin-gu, Seúl, República de Corea"},  # 서울특별시 광진구 긴고랑로14길 64, B1층 (중곡동)
    "business_reg_no": "840-81-04330",                          # 사업자등록번호 — 사업자등록증 (성동세무서, 2026-07-20)
    "tourism_reg_no": {"en": "2026-000016 (General Travel Agency)",
                       "es": "2026-000016 (Agencia de viajes general)"},  # 관광사업등록번호 / 업종: 종합여행업
}
# Postal address for search engines (structured data)
STREET_ADDRESS = "B1, 64 Gingorang-ro 14-gil, Gwangjin-gu"

# Page URLs per language. Keys are used everywhere to link pages and build hreflang.
PAGES = {
    "home":      {"en": "/",                                  "es": "/es/"},
    "about":     {"en": "/about/",                            "es": "/es/sobre-nosotros/"},
    "tailor":    {"en": "/private-tour/tailor-made-tour/",    "es": "/es/tour-privado/tour-a-medida/"},
    "silver":    {"en": "/private-tour/silver-tour/",         "es": "/es/tour-privado/tour-senior/"},
    "family":    {"en": "/private-tour/family-tour/",         "es": "/es/tour-privado/tour-familiar/"},
    "group":     {"en": "/b2b/group-tour/",                   "es": "/es/b2b/tour-de-grupo/"},
    "edu":       {"en": "/b2b/educational-travel/",           "es": "/es/b2b/viajes-educativos/"},
    "mice":      {"en": "/b2b/corporate-mice/",               "es": "/es/b2b/corporativo-mice/"},
    "programs":  {"en": "/programs/",                         "es": "/es/programas/"},
    "resources": {"en": "/resources/",                        "es": "/es/recursos/"},
    "work":      {"en": "/work-with-us/",                     "es": "/es/trabaja-con-nosotros/"},
    "terms":     {"en": "/terms/",                            "es": "/es/terminos/"},
    "privacy":   {"en": "/privacy/",                          "es": "/es/privacidad/"},
    "payment":   {"en": "/payment-cancellation/",             "es": "/es/pagos-y-cancelaciones/"},
}

# Program categories (Programs menu + Programs page sections). Anchor ids per language.
PROGRAM_ANCHORS = {
    "city":     {"en": "city-tour",            "es": "tour-por-la-ciudad"},
    "culture":  {"en": "cultural-experiences", "es": "experiencias-culturales"},
    "kpop":     {"en": "k-pop",                "es": "k-pop"},
    "beauty":   {"en": "beauty-wellness",      "es": "belleza-y-bienestar"},
    "edu":      {"en": "education",            "es": "educacion"},
    "business": {"en": "business-industry",    "es": "negocios-e-industria"},
}

# Brochures (5 legacy HTML pages + PDFs + the Resources page).
# Removed at the owner's request (2026-12-01): False = not built, old URLs redirect (site/_redirects).
# Set to True and run tools/legacy_docs.py + tools/build.py to bring them back.
BROCHURES = False

# Downloadable documents (legacy HTML pages are kept at their original URLs).
DOCUMENTS = [
    {"key": "profile",  "html": "/company-profile",          "pdf": "/files/tour-onda-company-profile.pdf"},
    {"key": "fit",      "html": "/fit-travel-solution",      "pdf": "/files/tour-onda-fit-travel-solution.pdf"},
    {"key": "group",    "html": "/group-tour-operations",    "pdf": "/files/tour-onda-group-tour-operations.pdf"},
    {"key": "visit",    "html": "/korea-visit-coordination", "pdf": "/files/tour-onda-korea-visit-coordination.pdf"},
    {"key": "programs", "html": "/programs-collection",      "pdf": "/files/tour-onda-programs-collection.pdf"},
]

# Pages removed at the owner's request (2026-11-30 feedback #21) and merged into another page.
# Their links now point to the target page; the old URLs redirect (site/_redirects).
MERGED = {"silver": "tailor", "family": "tailor"}

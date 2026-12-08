"""One-time asset preparation: logos, favicons, photos (WebP), OG images.
Run: python3 tools/prepare_assets.py  (needs Pillow). Sources live in assets-src/ (CI logo files, original photos)."""
from PIL import Image, ImageDraw, ImageFilter
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets-src')
OUT = os.path.join(ROOT, 'site', 'assets', 'img')
CI = os.path.join(SRC, 'ci'); OLD = os.path.join(SRC, 'photos')

def trim(im):
    bbox = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    return im.crop(bbox)

def save_logo(src, name, width):
    im = trim(Image.open(src).convert('RGBA'))
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    im.save(os.path.join(OUT, 'brand', name + '.png'), optimize=True)
    im.save(os.path.join(OUT, 'brand', name + '.webp'), quality=92, method=6)
    return im.size

sizes = {}
sizes['logo-horizontal'] = save_logo(os.path.join(CI, 'Horizontal_Logo.png'), 'logo-horizontal', 720)
sizes['logo-horizontal-white'] = save_logo(os.path.join(CI, 'Horizontal_Logo_White.png'), 'logo-horizontal-white', 720)
sizes['mark'] = save_logo(os.path.join(CI, 'Pictorial_Mark.png'), 'mark', 600)
sizes['mark-white'] = save_logo(os.path.join(CI, 'Pictorial_Mark_White.png'), 'mark-white', 600)

# favicons: colored mark centered on transparent square
mark = trim(Image.open(os.path.join(CI, 'Pictorial_Mark.png')).convert('RGBA'))
def square(im, size, pad=0.06, bg=None):
    canvas = Image.new('RGBA', (size, size), bg or (0, 0, 0, 0))
    inner = int(size * (1 - 2 * pad)); r = min(inner / im.width, inner / im.height)
    m = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    canvas.alpha_composite(m, ((size - m.width) // 2, (size - m.height) // 2)); return canvas
square(mark, 48).save(os.path.join(ROOT, 'site', 'favicon.png'))
square(mark, 512).save(os.path.join(OUT, 'brand', 'icon-512.png'))
square(mark, 192).save(os.path.join(OUT, 'brand', 'icon-192.png'))
square(mark, 180, pad=0.1, bg=(255, 255, 255, 255)).convert('RGB').save(os.path.join(ROOT, 'site', 'apple-touch-icon.png'))
square(mark, 64).save(os.path.join(ROOT, 'site', 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])

# photos: (source file, output name, alt-relevant note)
# Photos in ../photos-ai/ are AI-upscaled copies (2026-12-02) of small originals that looked blurry on screen:
# light noise removal (OpenCV) + ESRGAN x2-x4 (UpscalerJS esrgan-thick). The originals stay in assets-src/photos/
# and owner-photos/. Replace them as soon as better original photos arrive.
PHOTOS = {
 'hero-gyeongbokgung': '../photos-ai/hero-gyeongbokgung.jpg', 'palace-guard-ceremony': '../photos-ai/palace-guard-ceremony.jpg',
 'hanbok-group-palace': '../photos-ai/hanbok-group-palace.jpg', 'hanbok-group-gate': '../photos-ai/hanbok-group-gate.jpg',
 'university-campus': '../photos-ai/university-campus.jpg', 'taekwondo-students': '../photos-ai/taekwondo-students.jpg',
 # kpop-dance-class: new photo 2026-12-04 (original: owner-photos/30), AI-upscaled x4, bottom strip cropped
 'kpop-dance-class': '../photos-ai/kpop-dance-class.jpg', 'temple-stay': '../photos-ai/temple-stay.jpg',
 'jeju-sea-cave': '../photos-ai/jeju-sea-cave.jpg', 'cooking-class': '../photos-ai/cooking-class.jpg',
 'business-conference': '../photos-ai/business-conference.jpg', 'industrial-visit': '../photos-ai/industrial-visit.jpg',
 'seoul-lotte-tower': '../photos-ai/seoul-lotte-tower.jpg', 'spa-wellness': '../photos-ai/spa-wellness.jpg',
 'busan-drone-show': '../photos-ai/busan-drone-show.jpg', 'busan-sky-capsule': '../photos-ai/busan-sky-capsule.jpg',
 'dmz': '../photos-ai/dmz.jpg',
 # Local Culture photos sent 2026-12-04 (originals: owner-photos/31-32; 33 goes to the Palace & Hanbok gallery); the hanok village one is AI-upscaled x2
 'local-hanok-village': '../photos-ai/local-hanok-village.jpg',
 'local-folk-performance': '../owner-photos/32-local-folk-performance.jpg',
 'hanbok-friends': '../owner-photos/33-hanbok-friends.jpg',  # Palace Tour & Hanbok gallery
 # Cooking class photos sent 2026-12-04 (originals: owner-photos/27-28), AI-upscaled; cooking-class itself is now the team photo (27)
 'cooking-class-noodles': '../photos-ai/cooking-class-noodles.jpg',
 # Tour Onda's own tour photos (Oct 2026, owner's "이미지 모음"; customers consented to website use)
 'seniors-tangerine-picking': '../owner-photos/17-seniors-tangerine-picking.jpg',
 'group-seniors-bridge': '../owner-photos/05-group-seniors-stone-bridge.jpg',
 'gyeongju-bulguksa-pond': '../owner-photos/02-gyeongju-bulguksa-pond.jpg',
 'busan-blueline-park': '../photos-ai/busan-blueline-park.jpg',  # 2026-12-08: AI-cleaned (original: owner-photos/10), 3rd in the Busan gallery
 'jeju-seongsan': '../owner-photos/11-jeju-seongsan-cliff.jpg',
 'temple-lantern-tunnel': '../owner-photos/08-temple-lantern-tunnel.jpg',
 'folk-fan-dance': '../owner-photos/06-folk-fan-dance.jpg',
 'busan-gamcheon': '../owner-photos/09-busan-gamcheon-panorama.jpg',
 'seoul-starfield-library': '../owner-photos/21-seoul-starfield-library.jpg',
 'busan-yonggungsa': '../owner-photos/01-busan-haedong-yonggungsa.jpg',
 'jeju-oedolgae': '../owner-photos/12-jeju-oedolgae.jpg',
 'jeju-thatched-house': '../owner-photos/13-jeju-thatched-house.jpg',
 'jeju-silver-grass': '../owner-photos/14-jeju-silver-grass-hallasan.jpg',
 'temple-pagoda': '../owner-photos/07-temple-pagoda-chrysanthemum.jpg',
 'gyeongju-bulguksa-courtyard': '../owner-photos/03-gyeongju-bulguksa-courtyard.jpg',
 'mask-dance-busan': '../owner-photos/18-senior-mask-dancer-busan.jpg',
 'haegeum-player': '../photos-ai/haegeum-player.jpg',
}
meta = {}
for name, f in PHOTOS.items():
    im = Image.open(os.path.join(OLD, f)).convert('RGB')
    meta[name] = {'w': im.width, 'h': im.height}
    # WebP variants: 800 / 1200 / 1600 (main file) / 2400px wide, never larger than the original.
    # 2400px keeps large photos sharp on Retina screens (Programs gallery is ~1100px wide = 2200 device px).
    for tw, suffix in ((800, '-800'), (1200, '-1200'), (1600, ''), (2400, '-2400')):
        if im.width <= {'-1200': 1200, '-2400': 1600}.get(suffix, 0):
            continue                      # optional sizes only when the original is bigger
        tw = min(tw, im.width)
        th = round(im.height * tw / im.width)
        if tw != im.width:                # downscale, then a very light sharpen to keep detail crisp
            r = im.resize((tw, th), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.6, percent=35, threshold=2))
        else:
            r = im
        r.save(os.path.join(OUT, 'photos', f'{name}{suffix}.webp'), quality=84, method=6)
json.dump(meta, open(os.path.join(ROOT, 'tools', 'photo_sizes.json'), 'w'), indent=1)

# OG images (1200x630): photo right, ivory panel left with logo
hero = Image.open(os.path.join(OLD, PHOTOS['hero-gyeongbokgung'])).convert('RGB')
for lang, tag in (('en', 'South Korea Inbound DMC'), ('es', 'DMC en Corea del Sur')):
    og = Image.new('RGB', (1200, 630), (248, 245, 239))
    ph = hero.resize((round(hero.width * 630 / hero.height), 630), Image.LANCZOS)
    og.paste(ph.crop((ph.width - 720, 0, ph.width, 630)), (480, 0))
    fade = Image.new('L', (220, 630)); d = ImageDraw.Draw(fade)
    for x in range(220): d.line([(x, 0), (x, 630)], fill=int(255 * (1 - x / 220)))
    og.paste(Image.new('RGB', (220, 630), (248, 245, 239)), (480, 0), fade)
    lg = trim(Image.open(os.path.join(CI, 'Horizontal_Logo.png')).convert('RGBA')); lg = lg.resize((400, round(lg.height * 400 / lg.width)), Image.LANCZOS)
    og.paste(lg, (56, 288), lg)
    bar = Image.new('RGB', (1200, 10)); bd = ImageDraw.Draw(bar)
    stops = [(0, (26, 77, 128)), (0.55, (59, 181, 193)), (1, (213, 169, 67))]
    for x in range(1200):
        t = x / 1199
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a); bd.line([(x, 0), (x, 10)], fill=tuple(round(ca[i] + (cb[i] - ca[i]) * k) for i in range(3)))
    og.paste(bar, (0, 620))
    og.save(os.path.join(OUT, f'og-{lang}.jpg'), quality=86)
print('done', sizes)

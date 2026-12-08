"""Photos the owner adds to the Programs page without a developer.

How it works
  The owner uploads a photo (JPG / PNG / WebP) into one of the folders under `program-photos/`
  (one folder per program, numbered like the Programs page: 01 = Seoul ... 14 = Corporate).
  On every build this script:
    1. makes the web sizes (800 / 1200 / 1600 / 2400 px WebP, never larger than the original),
       turned upright from the camera's rotation info, with all camera data (GPS etc.) removed;
    2. adds them to the end of that program's slideshow, in file-name order;
    3. removes web files of photos that were deleted from the folder.
  Nothing here changes the photos a developer placed (tools/content.py "gallery").

Output (not kept in git; made again on every build):
  site/assets/img/photos/add-<program>-<hash>[-800|-1200|-2400].webp
  tools/owner_gallery.json   {"photos": {name: {"w", "h"}}, "gallery": {program: [names]}}

`tools/build.py` runs this automatically, so a normal build is all that is needed.
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "program-photos")
OUT = os.path.join(ROOT, "site", "assets", "img", "photos")
MANIFEST = os.path.join(ROOT, "tools", "owner_gallery.json")

# Folder name -> program key. The number is the program's number on the Programs page.
FOLDERS = {
    "01-seoul-city-tour": "seoul",
    "02-busan-tour": "busan",
    "03-jeju-discovery": "jeju",
    "04-dmz-tour": "dmz",
    "05-palace-tour-hanbok": "palace",
    "06-local-culture": "local",
    "07-cooking-class": "cooking",
    "08-taekwondo": "taekwondo",
    "09-temple-stay": "temple",
    "10-kpop-dance": "kpop",
    "11-k-beauty-wellness": "beauty",
    "12-university-visit": "university",
    "13-industrial-visit": "industrial",
    "14-corporate-meeting": "corporate",
}
EXTS = (".jpg", ".jpeg", ".png", ".webp")
SIZES = ((800, "-800"), (1200, "-1200"), (1600, ""), (2400, "-2400"))   # same as tools/prepare_assets.py


def _natural(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def _save_variants(im, name):
    from PIL import Image, ImageFilter
    for tw, suffix in SIZES:
        if im.width <= {"-1200": 1200, "-2400": 1600}.get(suffix, 0):
            continue                      # optional sizes only when the original is bigger
        tw = min(tw, im.width)
        th = round(im.height * tw / im.width)
        if tw != im.width:
            r = im.resize((tw, th), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.6, percent=35, threshold=2))
        else:
            r = im
        r.save(os.path.join(OUT, f"{name}{suffix}.webp"), quality=84, method=6)   # no exif= → camera data is dropped


def run(verbose=True):
    log = (lambda *a: print("[program-photos]", *a)) if verbose else (lambda *a: None)
    photos, gallery, warnings = {}, {}, []
    files = []
    for folder, key in FOLDERS.items():
        d = os.path.join(SRC, folder)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d), key=_natural):
            if fn.startswith(".") or fn.lower().startswith("readme"):
                continue
            if not fn.lower().endswith(EXTS):
                warnings.append(f"{folder}/{fn}: skipped — only JPG, PNG or WebP photos are used")
                continue
            files.append((folder, key, fn))
    if files:
        try:
            from PIL import Image, ImageOps
        except ImportError:
            sys.exit("[program-photos] Pillow is needed: pip install -r requirements.txt")
        os.makedirs(OUT, exist_ok=True)
    for folder, key, fn in files:
        path = os.path.join(SRC, folder, fn)
        data = open(path, "rb").read()
        name = f"add-{key}-{hashlib.sha1(data).hexdigest()[:10]}"   # new content → new name, so browsers never show an old copy
        try:
            im = Image.open(path)
            im = ImageOps.exif_transpose(im).convert("RGB")
        except Exception as e:                                     # unreadable or not really an image
            warnings.append(f"{folder}/{fn}: skipped — could not open the photo ({e.__class__.__name__})")
            continue
        if im.width < 1000:
            warnings.append(f"{folder}/{fn}: only {im.width}px wide — it may look blurry (1600px or wider is best)")
        if im.height > im.width:
            warnings.append(f"{folder}/{fn}: portrait photo — the slideshow is landscape, so top and bottom are cut off")
        if name not in photos:
            if not os.path.exists(os.path.join(OUT, f"{name}-800.webp")):
                _save_variants(im, name)
            photos[name] = {"w": im.width, "h": im.height}
            gallery.setdefault(key, []).append(name)
            log(f"{folder}/{fn} -> {name} ({im.width}x{im.height})")
    # remove web files of photos that are no longer in the folders
    if os.path.isdir(OUT):
        for fn in os.listdir(OUT):
            m = re.match(r"(add-[a-z]+-[0-9a-f]{10})(-\d+)?\.webp$", fn)
            if m and m.group(1) not in photos:
                os.remove(os.path.join(OUT, fn))
    json.dump({"photos": photos, "gallery": gallery}, open(MANIFEST, "w"), indent=1)
    for w in warnings:
        log("WARNING", w)
    log(f"{len(photos)} added photo(s) in {len(gallery)} program(s)")
    return photos, gallery


if __name__ == "__main__":
    run()

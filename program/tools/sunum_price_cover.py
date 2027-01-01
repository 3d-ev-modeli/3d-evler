"""Generate opt-in, price-bearing social previews from the published Excel price manifest.
The source gallery image and client view are never modified.
"""
from pathlib import Path
import hashlib
import html
import json
import re
from PIL import Image, ImageDraw, ImageFont

YELLOW = (254, 218, 36)
INK = (22, 22, 22)
BASE = "https://3d-ev-modeli.github.io/3d-evler/program/sunum/"
MARKER = '<meta name="propex-price-cover" content="true">'
UNITS = {"TRY": "TL", "USD": "USD", "EUR": "EUR"}

def canonical(ref):
    m = re.fullmatch(r"0*(\d+)([vd])", str(ref).strip().lower())
    return str(int(m[1])) + m[2] if m else ""

def lookup(records, ref):
    return next((value for key, value in records.items() if canonical(key) == canonical(ref)), None)

def price_text(price, currency):
    # Missing/invalid prices never produce a stale or invented number.
    if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0 or price != int(price) or currency not in UNITS:
        raise ValueError("Invalid price/currency")
    return f"{int(price):,}".replace(",", ".") + " " + UNITS[currency]

def font(size):
    for name in (r"C:\Windows\Fonts\arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise RuntimeError("No readable bold font for price cover")

def render(source, target, label):
    with Image.open(source) as original:
        im = original.convert("RGB")
    w, h = im.size
    if not (0.55 <= w/h <= 0.575):
        raise ValueError("Mobile preview must be 9:16")
    band = max(round(h * .105), 80)
    top = h - band
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, top, w, h), fill=YELLOW)
    size = round(w * .093)
    while size >= 20:
        f = font(size)
        x0, y0, x1, y1 = draw.textbbox((0, 0), label, font=f)
        if x1-x0 <= w*.86 and y1-y0 <= band*.72:
            break
        size -= 2
    draw.text(((w-x1+x0)/2-x0, top+(band-y1+y0)/2-y0), label, font=f, fill=INK)
    im.save(target, "JPEG", quality=92, optimize=True, subsampling=0)

def prepare_price_covers(site):
    site = Path(site)
    program = site / "program"
    manifest = json.loads((program/"config"/"portfolio-prices.json").read_text(encoding="utf-8"))
    links = json.loads((program/"config"/"video-links.json").read_text(encoding="utf-8"))
    count = 0
    for page in sorted((program/"sunum").glob("*/index.html")):
        body = page.read_text(encoding="utf-8")
        if MARKER not in body:
            continue
        data = json.loads(re.search(r'<script id="portfolio-data" type="application/json">(.*?)</script>', body, re.S).group(1))
        ref = data["ref"]
        if canonical(ref) != canonical(page.parent.name):
            raise ValueError(f"Cover ref mismatch: {ref}")
        if str(lookup(links.get("statuses", {}), ref) or "").strip():
            continue
        price = lookup(manifest.get("prices", {}), ref)
        currency = lookup(manifest.get("currencies", {}), ref)
        try:
            label = price_text(price, currency)
        except (ValueError, OverflowError, TypeError):
            print(f"{ref}: No valid price; keep original photo social preview.")
            continue
        first = data["photos"][0]
        if len(first)>2 and first[2]:
            raise ValueError(f"First photo cannot be a simulation: {ref}")
        source = page.parent/"media"/first[0]
        if source.parent != page.parent/"media" or not source.is_file():
            raise ValueError(f"Invalid cover source: {ref}")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()[:10]
        filename = f"whatsapp-cover-v1-{currency.lower()}-{int(price)}-{digest}.jpg"
        target = source.parent/filename
        render(source, target, label)
        url = BASE+page.parent.name+"/media/"+filename
        body, n = re.subn(r'(<meta property="og:image" content=")[^"]+(">)', lambda m: m[1]+html.escape(url, quote=True)+m[2], body, count=1)
        if n != 1:
            raise ValueError(f"Missing OG image: {ref}")
        page.write_text(body, encoding="utf-8")
        print(f"{ref}: WhatsApp price cover {label} => {filename}")
        count += 1
    return count

"""Append the canonical Excel-manifest price to opt-in social-preview titles.
The gallery image, layout and displayed listing title stay untouched.
"""
from pathlib import Path
import html
import json
import re

MARKER = '<meta name="propex-price-title" content="true">'
UNITS = {"TRY": "TL", "USD": "USD", "EUR": "EUR"}

def canonical(ref):
    m = re.fullmatch(r"0*(\d+)([vd])", str(ref).strip().lower())
    return str(int(m[1])) + m[2] if m else ""

def lookup(records, ref):
    return next((value for key, value in records.items() if canonical(key) == canonical(ref)), None)

def price_text(price, currency):
    if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0 or price != int(price) or currency not in UNITS:
        raise ValueError("Invalid price/currency")
    return f"{int(price):,}".replace(",", ".") + " " + UNITS[currency]

def prepare_price_covers(site):
    program = Path(site) / "program"
    manifest = json.loads((program/"config"/"portfolio-prices.json").read_text(encoding="utf-8"))
    mobile_path = program/"config"/"mobile-prices.json"
    mobile_manifest = json.loads(mobile_path.read_text(encoding="utf-8")) if mobile_path.is_file() else {}
    links = json.loads((program/"config"/"video-links.json").read_text(encoding="utf-8"))
    count = 0
    for page in sorted((program/"sunum").glob("*/index.html")):
        body = page.read_text(encoding="utf-8")
        if MARKER not in body:
            continue
        data = json.loads(re.search(r'<script id="portfolio-data" type="application/json">(.*?)</script>', body, re.S).group(1))
        ref = data["ref"]
        if canonical(ref) != canonical(re.sub(r"-(?:murat|firdevs)$", "", page.parent.name.lower())):
            raise ValueError(f"Preview ref mismatch: {ref}")
        if str(lookup(links.get("statuses", {}), ref) or "").strip():
            continue
        chosen = mobile_manifest if data.get("priceSource") == "mobile" else manifest
        try:
            label = price_text(lookup(chosen.get("prices", {}), ref),lookup(chosen.get("currencies", {}), ref))
        except (ValueError, OverflowError, TypeError):
            print(f"{ref}: No valid price; original preview title retained.")
            continue
        # Read the unpriced HTML title as source, so repeated builds never duplicate the suffix.
        title_match = re.search(r"<title>(.*?)</title>", body, re.S)
        if not title_match:
            raise ValueError(f"Missing title: {ref}")
        title = html.unescape(title_match.group(1)).strip() + " · " + label
        for attr in ('property="og:title"', 'name="twitter:title"'):
            pattern = r'(<meta ' + re.escape(attr) + r' content=")[^"]+(">)'
            body, n = re.subn(pattern, lambda m: m[1]+html.escape(title,quote=True)+m[2], body, count=1)
            if n != 1:
                raise ValueError(f"Missing preview metadata: {ref} {attr}")
        page.write_text(body, encoding="utf-8")
        print(f"{ref}: preview title {title}")
        count += 1
    return count

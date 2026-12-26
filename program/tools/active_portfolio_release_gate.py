import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PHRASE = "3D ve 360° interaktif gayrimenkul sunumu"
MANIFEST_PATH = ROOT / "program/config/active-portfolios.json"
PRICES_PATH = ROOT / "program/config/portfolio-prices.json"
VIEWER_PATH = ROOT / "program/index.html"
SHARE_UI_PATH = ROOT / "program/tools/approved-share-ui.js"
IMPORT_PATH = ROOT / "program/tools/drive_import.py"
CONFIG_PATH = ROOT / "program/config/portfolios.json"


def fail(message):
    print("FAIL: " + message, file=sys.stderr)
    raise SystemExit(1)


manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
prices = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
viewer = VIEWER_PATH.read_text(encoding="utf-8")
share_ui = SHARE_UI_PATH.read_text(encoding="utf-8")
importer = IMPORT_PATH.read_text(encoding="utf-8")
config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

portfolios = manifest.get("portfolios", [])
codes = [str(item.get("code", "")).upper() for item in portfolios]
if len(codes) < 13 or len(set(codes)) != len(codes):
    fail(f"active manifest must contain at least 13 unique portfolios; found {len(codes)}")
if set(prices.get("prices", {})) != set(codes):
    fail("price keys do not match active portfolio codes")
if ".floor-button.active {" not in viewer or "border-bottom: 3px solid #c51b24;" not in viewer:
    fail("shared viewer floor selection is missing the approved red underline")
if 'ref.textContent = String(refValue).replace(/^Ref\\s*:?\\s*/i' not in viewer:
    fail("shared viewer code label normalization is missing")
if 'ref.textContent = "Ref: "' in viewer or '"Ref: " + refMatch[1]' in viewer:
    fail("shared viewer still creates a Ref-prefixed code badge")
if "panorama-o-transparent.png" not in share_ui or "portfolio-video-expand" not in share_ui:
    fail("shared approved shell lacks the O mark or video expand control")
if "portfolio-prices.json" not in share_ui or 'cache: "no-store"' not in share_ui:
    fail("share UI does not read the price config without cache")
if "#portfolioInfoButton,#infoOpen,#infoDialog" not in share_ui:
    fail("approved share UI does not remove the old information dialog")
if "read_only=True" not in importer or "portfoy katalog" not in importer:
    fail("importer does not read the one approved Excel source in read-only mode")
if "portfolio-prices.json" not in importer or "active-portfolios.json" not in importer:
    fail("future importer does not keep shared price and active portfolio indexes in sync")

for item in portfolios:
    code = str(item["code"]).upper()
    path = ROOT / item["sharePath"]
    if not path.is_file():
        fail(f"{code}: share page missing: {item['sharePath']}")
    page = path.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", page, re.I | re.S)
    og_title = re.search(r'<meta\s+property=["\']og:title["\']\s+content=["\']([^"\']*)', page, re.I)
    twitter_title = re.search(r'<meta\s+name=["\']twitter:title["\']\s+content=["\']([^"\']*)', page, re.I)
    if not title or not title.group(1).strip():
        fail(f"{code}: share page title is missing")
    page_title = title.group(1).strip()
    if not og_title or og_title.group(1).strip() != page_title:
        fail(f"{code}: og:title does not match page title")
    if not twitter_title or twitter_title.group(1).strip() != page_title:
        fail(f"{code}: twitter:title does not match page title")
    description = re.search(r'<meta\\s+name=["\\']description["\\']\\s+content=["\\']([^"\\']*)', page, re.I)
    og_description = re.search(r'<meta\\s+property=["\\']og:description["\\']\\s+content=["\\']([^"\\']*)', page, re.I)
    twitter_description = re.search(r'<meta\\s+name=["\\']twitter:description["\\']\\s+content=["\\']([^"\\']*)', page, re.I)
    if bool(description) != bool(og_description) or bool(description) != bool(twitter_description):
        fail(f"{code}: description metadata is incomplete or duplicated inconsistently")
    if description and not (description.group(1).strip() == og_description.group(1).strip() == twitter_description.group(1).strip()):
        fail(f"{code}: description metadata values do not match")
    if "../tools/approved-share-ui.js" not in page:
        fail(f"{code}: shared approved UI is not loaded")
    if "infoTicker" not in page:
        fail(f"{code}: existing ticker is missing")
    if int(prices["prices"].get(code, 0)) <= 0:
        fail(f"{code}: invalid current price")

    image = re.search(r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']+)', page, re.I)
    if not image:
        fail(f"{code}: og:image is missing")
    image_url = image.group(1).split("?", 1)[0]
    for meta in ("og:image:secure_url", "twitter:image"):
        found = re.search(rf'<meta\s+(?:property|name)=["\']{re.escape(meta)}["\']\s+content=["\']([^"\']+)', page, re.I)
        if not found or found.group(1).split("?", 1)[0] != image_url:
            fail(f"{code}: {meta} does not match og:image")
    cover_path = ROOT / "program/covers" / image_url.rsplit("/", 1)[-1]
    if not cover_path.is_file():
        fail(f"{code}: cover asset missing: {cover_path.name}")
    with Image.open(cover_path) as cover:
        if cover.width < 1000 or not 1.45 <= cover.width / cover.height <= 1.9:
            fail(f"{code}: cover aspect/resolution is outside the approved horizontal range")

    key = "ref-" + code.lower()
    if code == "076V":
        floors = list((ROOT / "program/share/ref-076v").glob("*.glb"))
    else:
        record = (config.get("villas") or {}).get(key)
        if not record:
            fail(f"{code}: viewer config record is missing")
        floors = [name for name in (record.get("floors") or {}) if str(name).lower().endswith(".glb")]
    if not floors:
        fail(f"{code}: no floor GLBs registered")

print(f"PASS: {len(portfolios)} active portfolio pages, prices, covers, metadata, shared UI and floor records")

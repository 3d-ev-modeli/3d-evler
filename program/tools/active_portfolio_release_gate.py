import html
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "program/config/active-portfolios.json"
PRICES_PATH = ROOT / "program/config/portfolio-prices.json"
VIEWER_PATH = ROOT / "program/index.html"
SHARE_UI_PATH = ROOT / "program/tools/approved-share-ui.js"
IMPORT_PATH = ROOT / "program/tools/drive_import.py"
CONFIG_PATH = ROOT / "program/config/portfolios.json"
EXPECTED_CODES = {
    "024V", "065V", "066V", "067V", "068V", "070V", "071V", "072V",
    "074V", "075V", "076V", "080D", "081D",
}
PUBLIC_BASE = "https://3d-ev-modeli.github.io/3d-evler/"


def fail(message):
    print("FAIL: " + message, file=sys.stderr)
    raise SystemExit(1)


def meta(page, attr, key):
    match = re.search(
        r'<meta\b(?=[^>]*\b' + attr + r'=["\']' + re.escape(key) +
        r'["\'])[^>]*\bcontent=["\']([^"\']*)["\'][^>]*>',
        page, re.I
    )
    return html.unescape(match.group(1)) if match else None


manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
prices = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
viewer = VIEWER_PATH.read_text(encoding="utf-8")
share_ui = SHARE_UI_PATH.read_text(encoding="utf-8")
importer = IMPORT_PATH.read_text(encoding="utf-8")
config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

portfolios = manifest.get("portfolios", [])
codes = [str(item.get("code", "")).upper() for item in portfolios]
if set(codes) != EXPECTED_CODES or len(codes) != len(set(codes)):
    fail("active manifest must contain exactly the 13 approved unique portfolios")
if set(prices.get("prices", {})) != EXPECTED_CODES:
    fail("price keys do not match the approved active portfolio codes")
if set(prices.get("currencies", {})) != EXPECTED_CODES:
    fail("currency keys do not match the approved active portfolio codes")
if any(currency not in ("TRY", "USD") for currency in prices["currencies"].values()):
    fail("currency value is not an approved currency")
if prices.get("source") != r"C:\Users\msi\Desktop\portfoy katalog\portfoyler.xlsx":
    fail("price source is not the sole approved desktop workbook")
if prices["currencies"].get("080D") != "USD":
    fail("080D workbook currency is USD and must stay USD")
if ".floor-button.active {" not in viewer or "border-bottom: 3px solid #c51b24;" not in viewer:
    fail("shared viewer floor selection is missing the approved red underline")
if 'ref.textContent = String(refValue).replace(/^Ref\\s*:?\\s*/i' not in viewer:
    fail("shared viewer code label normalization is missing")
if 'ref.textContent = "Ref: "' in viewer or '"Ref: " + refMatch[1]' in viewer:
    fail("shared viewer still creates a Ref-prefixed code badge")
if "panorama-o-transparent.png" not in share_ui or "portfolio-video-expand" not in share_ui:
    fail("shared approved shell lacks the O mark or video expand control")
if "portfolio-prices.json" not in share_ui or 'cache: "no-store"' not in share_ui:
    fail("share UI does not read current prices without cache")
if "data?.currencies?.[code]" not in share_ui or "currency === \"USD\"" not in share_ui:
    fail("share UI does not preserve the workbook currency")
if 'existingPriceBadge.style.visibility = "hidden"' in share_ui:
    fail("share UI hides the last valid price before validating a new one")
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
    if not item.get("detailDocumentId") or not item.get("priceCell"):
        fail(f"{code}: Drive detail source and Excel price cell must be recorded")
    if prices["currencies"].get(code) != item.get("currency"):
        fail(f"{code}: currency differs between price data and portfolio manifest")
    if int(prices["prices"].get(code, 0)) <= 0:
        fail(f"{code}: invalid current price")

    page = path.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", page, re.I | re.S)
    og_title = meta(page, "property", "og:title")
    twitter_title = meta(page, "name", "twitter:title")
    if not title or not title.group(1).strip():
        fail(f"{code}: share page title is missing")
    page_title = html.unescape(title.group(1).strip())
    if not og_title or og_title.strip() != page_title:
        fail(f"{code}: og:title does not match page title")
    if not twitter_title or twitter_title.strip() != page_title:
        fail(f"{code}: twitter:title does not match page title")
    if page_title != item.get("shareTitle", "").strip():
        fail(f"{code}: title differs from the verified Drive-derived manifest")

    description = meta(page, "name", "description")
    og_description = meta(page, "property", "og:description")
    twitter_description = meta(page, "name", "twitter:description")
    expected_description = item.get("shareDescription", "")
    if not description or not og_description or not twitter_description:
        fail(f"{code}: Drive-derived description metadata is missing")
    if not (description == og_description == twitter_description):
        fail(f"{code}: description metadata values do not match")
    if description != expected_description:
        fail(f"{code}: description differs from the verified Drive-derived manifest")
    combined = page_title + "\n" + description
    if code in combined or "Ref:" in combined or re.search(r"\b\d{1,2}\s*\+\s*\d{1,2}\b", combined):
        fail(f"{code}: share metadata repeats code, Ref prefix, or room count")

    if "../tools/approved-share-ui.js" not in page:
        fail(f"{code}: shared approved UI is not loaded")
    if "infoTicker" not in page:
        fail(f"{code}: existing ticker is missing")
    expected_url = PUBLIC_BASE + item["sharePath"]
    canonical = re.search(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)', page, re.I)
    og_url = meta(page, "property", "og:url")
    if not canonical or canonical.group(1) != expected_url or og_url != expected_url:
        fail(f"{code}: canonical/og:url do not preserve the current customer path")

    image = re.search(r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']+)', page, re.I)
    if not image:
        fail(f"{code}: og:image is missing")
    image_url = image.group(1).split("?", 1)[0]
    for meta_name in ("og:image:secure_url", "twitter:image"):
        found = re.search(r'<meta\s+(?:property|name)=["\']' + re.escape(meta_name) + r'["\']\s+content=["\']([^"\']+)', page, re.I)
        if not found or found.group(1).split("?", 1)[0] != image_url:
            fail(f"{code}: {meta_name} does not match og:image")
    cover_path = ROOT / "program/covers" / image_url.rsplit("/", 1)[-1]
    if not cover_path.is_file():
        fail(f"{code}: cover asset missing: {cover_path.name}")
    with Image.open(cover_path) as cover:
        expected_size = (1200, 779) if code == "066V" else (1200, 675)
        if cover.size != expected_size:
            fail(f"{code}: cover is {cover.size}, expected {expected_size[0]}x{expected_size[1]}")

    key = "ref-" + code.lower()
    if code == "076V":
        floors = list((ROOT / "program/share/ref-076v").glob("*.glb"))
    else:
        record = (config.get("villas") or {}).get(key)
        if not record:
            fail(f"{code}: viewer config record is missing")
        floors = record.get("floors") or {}
        if not isinstance(floors, dict) or not floors:
            fail(f"{code}: no floors are registered")
        for floor_name, floor_record in floors.items():
            if not str(floor_name).lower().endswith(".glb") or not isinstance(floor_record, dict):
                fail(f"{code}: invalid floor record {floor_name}")
            if not (floor_record.get("driveModelId") or floor_record.get("url")):
                # The viewer resolves portfolio-local GLBs as ./<folder>/<floor>.glb.
                # Check that exact runtime location instead of assuming they live
                # under program/share; this preserves each portfolio's real source path.
                local_model = ROOT / "program" / key / floor_name
                if not local_model.is_file():
                    fail(f"{code}: floor model source missing at runtime path {local_model.relative_to(ROOT)}")
    if not floors:
        fail(f"{code}: no floor GLBs registered")

print(f"PASS: {len(portfolios)} active portfolio pages, currency-safe prices, Drive metadata, covers, shared UI and floor records")

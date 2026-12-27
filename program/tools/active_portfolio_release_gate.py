import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image
from cover_protection import compare_preserved_regions, verify_badges, verify_location_label, verify_panorama_o_asset
from approved_cover_renderer import cover_location
from release_contracts import verify_cancelled_pilot_isolated, verify_price_record, verify_same_active_scope, verify_ticker_groups

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "program/config/active-portfolios.json"
PRICES_PATH = ROOT / "program/config/portfolio-prices.json"
VIEWER_PATH = ROOT / "program/index.html"
SHARE_UI_PATH = ROOT / "program/share/approved-share-ui-v2.js"
CONFIG_PATH = ROOT / "program/config/portfolios.json"


def fail(message):
    print("FAIL: " + message, file=sys.stderr)
    raise SystemExit(1)


manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
prices = json.loads(PRICES_PATH.read_text(encoding="utf-8"))
viewer = VIEWER_PATH.read_text(encoding="utf-8")
share_ui = SHARE_UI_PATH.read_text(encoding="utf-8")
config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

base_ref = "origin/main" if os.getenv("GITHUB_EVENT_NAME") == "pull_request" else "HEAD^"
try:
    base_prices = json.loads(subprocess.check_output(
        ["git", "show", f"{base_ref}:program/config/portfolio-prices.json"],
        cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8"))
    base_manifest = json.loads(subprocess.check_output(
        ["git", "show", f"{base_ref}:program/config/active-portfolios.json"],
        cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8"))
except (subprocess.CalledProcessError, json.JSONDecodeError) as exc:
    fail(f"cannot read baseline portfolio/price manifest from {base_ref}: {exc}")

portfolios = manifest.get("portfolios", [])
codes = [item.get("code") for item in portfolios]
try:
    verify_same_active_scope(base_manifest.get("portfolios", []), portfolios)
except ValueError as exc:
    fail(str(exc))
if set(prices.get("prices", {})) != set(codes):
    fail("price keys do not match active portfolio codes")
if ".floor-button.active" not in viewer or "border-bottom: 3px solid #c51b24" not in viewer:
    fail("shared viewer floor selection is missing the approved red underline")
if "Ref:" in viewer or "replace(" not in share_ui:
    fail("shared viewer code badge must omit the Ref prefix")
if "panorama-o-nunito-approved.png" not in share_ui or "replaceChildren(im)" not in share_ui or "panorama-o-transparent.png" in share_ui or "portfolioVideoExpand" not in share_ui:
    fail("shared approved shell lacks the O mark or video expand control")
o_asset_path = ROOT / "program/media/panorama-o-nunito-approved.png"
if not o_asset_path.is_file():
    fail("approved Nunito O+center-dot source asset is missing")
try:
    verify_panorama_o_asset(o_asset_path.read_bytes())
except ValueError as exc:
    fail(str(exc))

for item in portfolios:
    code = item["code"]
    path = ROOT / item["sharePath"]
    if not path.is_file():
        fail(f"{code}: share page missing: {item['sharePath']}")
    page = path.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", page, re.I | re.S)
    og_title = re.search(r'<meta\s+property=["\']og:title["\']\s+content=["\']([^"\']*)', page, re.I)
    twitter_title = re.search(r'<meta\s+name=["\']twitter:title["\']\s+content=["\']([^"\']*)', page, re.I)
    title_value = html.unescape(title.group(1).strip()) if title else ""
    og_value = html.unescape(og_title.group(1).strip()) if og_title else ""
    twitter_value = html.unescape(twitter_title.group(1).strip()) if twitter_title else ""
    if not title_value or title_value != og_value or title_value != twitter_value:
        fail(f"{code}: page, og and twitter titles do not match")
    if title_value != item.get("shareTitle", ""):
        fail(f"{code}: title differs from normalized manifest metadata")
    if re.match(r"(?i)^ref\s*:", title_value):
        fail(f"{code}: title contains the forbidden Ref prefix")
    descriptions = re.findall(r'<meta\s+(?:property=["\']og:description["\']|name=["\'](?:twitter:description|description)["\'])\s+content=["\']([^"\']*)', page, re.I)
    description_values = [html.unescape(value).strip() for value in descriptions]
    if len(description_values) != 3 or not description_values[0] or any(value != description_values[0] for value in description_values):
        fail(f"{code}: share descriptions do not match")
    if description_values[0] != item.get("shareDescription", "").strip():
        fail(f"{code}: description differs from normalized manifest metadata")
    if code == "070V" and "mimar sinan" in (title_value + "\n" + description_values[0]).casefold():
        fail("070V: stale Mimar Sinan location leaked into share metadata")
    expected_ui = "./approved-share-ui-066.js" if code == "066V" else "./approved-share-ui-v2.js"
    if expected_ui not in page:
        fail(f"{code}: expected shared UI asset is not loaded")
    if code == "066V":
        legacy_ui = ROOT / "program/share/approved-share-ui-066.js"
        if not legacy_ui.is_file() or "approvedLocationButton" not in legacy_ui.read_text(encoding="utf-8"):
            fail("066V: published legacy UI lacks the validated Excel-coordinate Maps button")
    if code != "066V" and "../tools/approved-share-ui.js" in page:
        fail(f"{code}: obsolete UI dependency remains")
    if "infoTicker" not in page:
        fail(f"{code}: existing ticker is missing")
    try:
        verify_ticker_groups(page, item)
        verify_cancelled_pilot_isolated(item.get("sharePath", ""), page)
    except ValueError as exc:
        fail(str(exc))
    if int(prices["prices"].get(code, 0)) <= 0:
        fail(f"{code}: invalid current price")
    currency = prices.get("currencies", {}).get(code)
    if currency not in {"TRY", "USD"}:
        fail(f"{code}: invalid price currency")
    try:
        verify_price_record(code, int(prices["prices"].get(code, 0)), currency)
    except ValueError as exc:
        fail(str(exc))
    old_amount = int(base_prices.get("prices", {}).get(code, 0))
    old_currency = base_prices.get("currencies", {}).get(code)
    price_changed = (old_amount != int(prices["prices"].get(code, 0))
                     or old_currency != currency)
    if old_amount <= 0 or old_currency not in {"TRY", "USD"}:
        fail(f"{code}: baseline price/currency is missing or invalid")

    image = re.search(r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']+)', page, re.I)
    if not image:
        fail(f"{code}: og:image is missing")
    image_url = image.group(1).split("?", 1)[0]
    for meta in ("og:image:secure_url", "twitter:image"):
        attr = "property" if meta.startswith("og:") else "name"
        found = re.search(rf'<meta\s+{attr}=["\']{re.escape(meta)}["\']\s+content=["\']([^"\']+)', page, re.I)
        if not found or found.group(1).split("?", 1)[0] != image_url:
            fail(f"{code}: {meta} does not match og:image")
    cover_path = ROOT / "program/covers" / image_url.rsplit("/", 1)[-1]
    if not cover_path.is_file():
        fail(f"{code}: cover asset missing: {cover_path.name}")
    with Image.open(cover_path) as cover:
        # 066V retains its approved original 1200x779 crop. The other current
        # branded covers use the 1200x675 16:9 template.
        if code != "066V" and cover.size != (1200, 675):
            fail(f"{code}: cover is {cover.size}, expected 1200x675")
    try:
        verify_badges(cover_path.read_bytes(), code)
        if code == "066V":
            expected_location = cover_location(item.get("caption", ""))
            image_alt = re.search(r'<meta\s+property=["\']og:image:alt["\']\s+content=["\']([^"\']+)', page, re.I)
            alt_value = html.unescape(image_alt.group(1)).strip() if image_alt else ""
            if alt_value != item.get("caption", ""):
                fail("066V: cover alt text does not match the exact manifest caption")
            verify_location_label(cover_path.read_bytes(), code, expected_location)
    except ValueError as exc:
        fail(str(exc))

    try:
        old_page = subprocess.check_output(["git", "show", f"{base_ref}:{item['sharePath']}"], cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8")
        iframe_re = r'<iframe\b[^>]*\bsrc=["\']([^"\']+)'
        old_iframe = re.search(iframe_re, old_page, re.I)
        new_iframe = re.search(iframe_re, page, re.I)
        if not old_iframe or not new_iframe or old_iframe.group(1) != new_iframe.group(1):
            fail(f"{code}: customer viewer/iframe URL changed")
        old_image_match = re.search(r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']+)', old_page, re.I)
        if not old_image_match:
            fail(f"{code}: base cover metadata is missing")
        old_name = old_image_match.group(1).split("?", 1)[0].rsplit("/", 1)[-1]
        old_bytes = subprocess.check_output(["git", "show", f"{base_ref}:program/covers/{old_name}"], cwd=ROOT, stderr=subprocess.DEVNULL)
        current_name = image_url.rsplit("/", 1)[-1]
        if current_name != old_name:
            if price_changed:
                report = compare_preserved_regions(
                    old_bytes, cover_path.read_bytes(), code,
                    allow_price_text_update=True)
                print(f"PASS: {code} verified-price text-only cover update {report}")
            else:
                report = compare_preserved_regions(old_bytes, cover_path.read_bytes(), code)
                print(f"PASS: {code} cover preservation {report}")
        elif price_changed:
            fail(f"{code}: validated price changed but its cover image was not regenerated")
    except subprocess.CalledProcessError as exc:
        fail(f"{code}: cannot compare current cover against {base_ref}: {exc}")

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

print(f"PASS: {len(portfolios)} active portfolio pages, detail metadata, prices/currencies, covers, shared UI and floor records")



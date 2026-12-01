"""Update prices and share covers only; never import models or videos."""
import argparse
import json
import os
from pathlib import Path
from drive_import import Drive, refresh_other_covers, apply_plan
from video_links import read_drive_catalog, typed_ref, format_price

def plan(drive, root, catalog, base_url, font):
    root = Path(root)
    config_path = "program/config/portfolios.json"
    links_path = "program/config/video-links.json"
    config_bytes = (root / config_path).read_bytes()
    config = json.loads(config_bytes)
    links = json.loads((root / links_path).read_bytes())
    old_prices = links.get("prices", {})
    incoming = catalog["prices"]
    prices = dict(old_prices)
    changed = []
    for record in config.get("villas", {}).values():
        ref = str(record.get("ref", ""))
        if not ref or ref[-1] not in "vd" or not record.get("driveFolderId"):
            continue
        key = typed_ref(ref, ref[-1])
        if key not in incoming:
            continue
        value = incoming[key]
        if format_price(value) != format_price(old_prices.get(key, "")):
            if not format_price(value):
                print("UYARI: Invalid or empty price for " + ref)
                continue
            prices[key] = value
            changed.append(ref)
    from video_links import published_links
    links_changed = False
    published = published_links(catalog, config)
    for field in ("photos", "locations", "drones"):
        if field not in catalog:
            continue
        values = dict(links.get(field, {}))
        for key, value in published[field].items():
            if key in catalog[field]:
                if value:
                    values[key] = value
                else:
                    values.pop(key, None)
        if links.get(field, {}) != values:
            links[field] = values
            links_changed = True
    if catalog.get("statuses"):
        statuses = dict(links.get("statuses", {}))
        for key, value in published["statuses"].items():
            if key in catalog["statuses"]:
                if value:
                    statuses[key] = value
                else:
                    statuses.pop(key, None)

        if links.get("statuses", {}) != statuses:
            links["statuses"] = statuses
            links_changed = True

    if not changed:
        if not links_changed:
            return {}, []
        return {links_path: (json.dumps(links, ensure_ascii=True, indent=2) + "\n").encode()}, []
    pending = {config_path: config_bytes}
    refresh_other_covers(drive, root, pending, {"prices": prices}, "", base_url, font)
    links["prices"] = prices
    pending[links_path] = (json.dumps(links, ensure_ascii=True, indent=2) + "\n").encode()
    return pending, changed

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    args = parser.parse_args()
    drive = Drive(os.environ.get("GOOGLE_DRIVE_API_KEY", ""))
    catalog = read_drive_catalog(drive, args.root)
    if catalog is None:
        raise RuntimeError("Price catalog unavailable")
    pending, refs = plan(drive, args.root, catalog, args.base_url, args.font)
    files = apply_plan(args.root, pending)
    print("Updated portfolios:", ", ".join(refs) or "none")
    print("Changed files:", len(files))

if __name__ == "__main__":
    main()


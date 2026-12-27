"""Render approved cover-strip changes on the current branded cover image.

The source bytes must be the current published JPEG, never the original Drive
photo. The renderer changes only the yellow strip and, for the explicit 067V
exception, may add the approved 3D mark because its real GLBs exist. It never
adds a 360 mark without a verified panorama source.
"""
from __future__ import annotations

from io import BytesIO
import os
import re

from PIL import Image, ImageDraw, ImageFont

YELLOW = (254, 218, 36)  # JPEG-safe rendering of approved #FEDA24
RED = (197, 27, 36)
FONT_REGULAR = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"


def _font(path: str, size: int, *, bold: bool = False):
    """Use Arial on Windows; use a metric-compatible system sans in CI."""
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        if os.name == "nt":
            raise
        # GitHub's Ubuntu runners include DejaVu Sans. The production desktop
        # updater runs on Windows and always resolves the approved Arial files.
        fallback = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(fallback, size)


def cover_location(caption: str) -> str:
    """Keep district/neighborhood/optional site; strip final listing descriptor."""
    parts = [part.strip() for part in caption.split("·") if part.strip()]
    if len(parts) < 3:
        raise ValueError(f"Cover caption lacks a final listing descriptor: {caption!r}")
    last = parts[-1]
    if not re.search(r"(?i)(?:\d\s*\+\s*\d|satılık|villa|daire|müstakil|natamam)", last):
        raise ValueError(f"Cover caption's last section is not a listing descriptor: {caption!r}")
    result = " · ".join(parts[:-1])
    if len(parts[:-1]) < 2:
        raise ValueError(f"Cover caption lacks district and neighborhood: {caption!r}")
    return result


def _band_top(image: Image.Image) -> int:
    px = image.load()
    x = image.width // 2
    start = max(0, image.height - 170)
    for y in range(start, image.height - 30):
        r, g, b = px[x, y]
        if r >= 220 and 180 <= g <= 245 and b <= 95:
            return y
    raise ValueError("Approved yellow cover strip not found")


def _price_box(image: Image.Image, band_top: int) -> tuple[int, int, int]:
    px = image.load()
    rows = []
    for y in range(band_top + 4, image.height - 3):
        xs = [x for x in range(800, image.width - 5)
              if px[x, y][0] > 130 and px[x, y][1] < 115 and px[x, y][2] < 140]
        if not xs:
            continue
        runs = []
        start = prev = xs[0]
        for x in xs[1:]:
            if x > prev + 1:
                runs.append((start, prev + 1))
                start = x
            prev = x
        runs.append((start, prev + 1))
        longest = max(runs, key=lambda run: run[1] - run[0])
        if longest[1] - longest[0] > 120:
            rows.append((y, longest[0], longest[1]))
    if not rows:
        raise ValueError("Current red price box not found on the yellow strip")
    y, left, right = max(rows, key=lambda row: row[2] - row[1])
    return left, right, y


def _fmt_price(value: int, currency: str) -> str:
    if currency not in {"TRY", "USD"}:
        raise ValueError(f"Unsupported currency {currency!r}")
    return f"{value:,}".replace(",", ".") + (" USD" if currency == "USD" else " TL")


def render_approved_cover(
    source_bytes: bytes,
    code: str,
    full_caption: str,
    amount: int | None = None,
    currency: str | None = None,
    *,
    update_price: bool = False,
    approved_068_cover: bytes | None = None,
    add_3d_badge: bool = False,
) -> tuple[bytes, dict]:
    """Render location strip and optionally price onto the existing cover.

    With ``update_price=False`` the published price artwork is left intact; it
    is intended for a typography-only batch. Price updates redraw only the
    already-established yellow strip, leaving photo, code, logo and badges
    unchanged.
    """
    if not re.fullmatch(r"\d{3}[VD]", code):
        raise ValueError(f"Invalid portfolio code: {code!r}")
    location = cover_location(full_caption)
    image = Image.open(BytesIO(source_bytes)).convert("RGB")
    width, height = image.size
    band_y = _band_top(image)
    band_h = height - band_y
    price_left, price_right, price_mid_y = _price_box(image, band_y)
    # Use the approved 068V layout consistently. Keep the existing O logo and
    # red price box outside the painted location-text area.
    text_left = 129
    # Older 066V banner had its label start at x≈100. Clear that entire legacy
    # text area while leaving the original O (ending before x=96) untouched.
    # Draw the replacement at the shared 068V-aligned x=129 start.
    clear_text_left = 96 if code == "066V" else text_left
    right_edge = price_right if update_price else price_left - 12
    draw = ImageDraw.Draw(image)
    draw.rectangle((clear_text_left, band_y, right_edge, height - 1), fill=YELLOW)

    price_text = None
    if update_price:
        if amount is None or amount <= 0 or currency not in {"TRY", "USD"}:
            raise ValueError("A valid amount and currency are required to update the price")
        price_text = _fmt_price(amount, currency)
        price_font_size = 32
        while price_font_size >= 20:
            price_font = _font(FONT_BOLD, price_font_size, bold=True)
            if draw.textlength(price_text, font=price_font) + 32 <= right_edge - text_left - 80:
                break
            price_font_size -= 1
        else:
            raise ValueError(f"{code}: price cannot fit on the approved cover strip")
        box_h = max(52, min(66, round(band_h * 0.60)))
        box_w = round(draw.textlength(price_text, font=price_font)) + 32
        box_left = right_edge - box_w
        y0 = round(price_mid_y - box_h / 2)
        y1 = y0 + box_h
        draw.rounded_rectangle((box_left, y0, right_edge - 1, y1), radius=8, fill=RED)
        draw.text(((box_left + right_edge - 1) / 2, (y0 + y1) / 2 - 1), price_text,
                  font=price_font, fill="white", anchor="mm")
        text_right = box_left - 20
    else:
        text_right = right_edge

    font_size = 36
    while font_size >= 28:
        location_font = _font(FONT_REGULAR, font_size)
        if draw.textlength(location, font=location_font) <= text_right - text_left - 6:
            break
        font_size -= 1
    else:
        raise ValueError(f"{code}: location/site label does not fit at readable minimum")
    draw.text((text_left + 2, band_y + band_h / 2), location, font=location_font,
              fill="#111111", anchor="lm")

    badge_added = False
    if add_3d_badge:
        if code != "067V" or approved_068_cover is None:
            raise ValueError("Only the documented 067V badge addition may use the 068V reference")
        ref = Image.open(BytesIO(approved_068_cover)).convert("RGBA")
        if ref.size != image.size or image.size != (1200, 675):
            raise ValueError("3D badge source/target dimensions must match the approved 1200x675 template")
        # Exact badge body crop from the approved 068V sample; mask only its
        # rounded silhouette, so none of the 068V photograph is transferred.
        box = (1075, 29, 1168, 106)
        badge = ref.crop(box)
        mask = Image.new("L", badge.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, badge.width - 1, badge.height - 1),
                                               radius=12, fill=255)
        target = image.convert("RGBA")
        target.paste(badge, box[:2], mask)
        image = target.convert("RGB")
        badge_added = True

    output = BytesIO()
    image.save(output, format="JPEG", quality=100, subsampling=0, optimize=True)
    return output.getvalue(), {
        "code": code,
        "location": location,
        "font": "Arial regular",
        "font_px": font_size,
        "text_px": round(draw.textlength(location, font=location_font)),
        "text_available_px": text_right - text_left - 6,
        "text_left": text_left,
        "clear_text_left": clear_text_left,
        "size": image.size,
        "band_y": band_y,
        "price_preserved": not update_price,
        "price_text": price_text,
        "added_3d_badge": badge_added,
        "360_badge_added": False,
    }


def protected_pixel_report(before_bytes: bytes, after_bytes: bytes, code: str,
                           added_3d_badge: bool = False) -> dict:
    """Compare protected regions, allowing only banner text/price and listed badge change."""
    import numpy as np

    before = Image.open(BytesIO(before_bytes)).convert("RGB")
    after = Image.open(BytesIO(after_bytes)).convert("RGB")
    if before.size != after.size:
        raise ValueError(f"{code}: cover dimensions changed from {before.size} to {after.size}")
    width, height = before.size
    y0 = _band_top(before)
    left = 100 if code == "066V" else 129
    # Everything outside the banner text/price area is protected. The O occupies
    # the left 120 px; the user's selected 068V layout never paints over it.
    allowed = np.zeros((height, width), dtype=bool)
    allowed[y0:, left:] = True
    allowed[y0:, :120] = False
    if added_3d_badge:
        allowed[24:112, 1068:1175] = True
    a = np.asarray(before, dtype=np.int16)
    b = np.asarray(after, dtype=np.int16)
    delta = np.abs(a - b)
    protected = delta[~allowed]
    mae = float(protected.mean()) if protected.size else 0.0
    changed = float((protected.max(axis=1) > 24).mean()) if protected.size else 0.0
    result = {"mae_protected": round(mae, 4), "fraction_pixels_gt24": round(changed, 6),
              "size": before.size, "protected_pixels": int(protected.size // 3)}
    if mae > 2.5 or changed > 0.015:
        raise ValueError(f"{code}: unexpected protected-image change: {result}")
    return result


"""Automatic preservation checks for approved WhatsApp cover updates."""
from __future__ import annotations

from io import BytesIO
from PIL import Image, ImageChops, ImageStat


def _yellow_rows(image: Image.Image) -> list[int]:
    rgb = image.convert("RGB")
    pixels = rgb.load()
    rows = []
    for y in range(round(rgb.height * 0.72), rgb.height):
        count = sum(1 for x in range(rgb.width) if (lambda p: p[0] >= 220 and 175 <= p[1] <= 245 and p[2] <= 110)(pixels[x, y]))
        if count >= round(rgb.width * 0.52):
            rows.append(y)
    return rows


def banner_top(image: Image.Image) -> int:
    rows = _yellow_rows(image)
    if not rows:
        raise ValueError("approved yellow banner not found")
    return rows[0]


def red_price_left(image: Image.Image, top: int) -> int:
    rgb = image.convert("RGB")
    px = rgb.load()
    candidates = []
    for y in range(top + 4, rgb.height):
        runs = []
        start = None
        for x in range(800, rgb.width):
            r, g, b = px[x, y]
            hit = r > 130 and g < 115 and b < 140
            if hit and start is None:
                start = x
            elif not hit and start is not None:
                if x - start > 120:
                    runs.append((start, x))
                start = None
        if start is not None and rgb.width - start > 120:
            runs.append((start, rgb.width))
        if runs:
            candidates.append(max(runs, key=lambda item: item[1] - item[0]))
    if not candidates:
        raise ValueError("red price box missing from yellow banner")
    return max(candidates, key=lambda item: item[1] - item[0])[0]


def _price_box_bounds(image: Image.Image) -> tuple[int, int, int, int]:
    """Locate the existing red price-box silhouette, excluding unrelated cover art."""
    rgb = image.convert("RGB")
    top = banner_top(rgb)
    pixels = rgb.load()
    xs: list[int] = []
    ys: list[int] = []
    for y in range(top + 2, rgb.height):
        for x in range(round(rgb.width * 0.65), rgb.width):
            r, g, b = pixels[x, y]
            if r > 135 and g < 120 and b < 145:
                xs.append(x)
                ys.append(y)
    if not xs:
        raise ValueError("red price box missing from yellow banner")
    bounds = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
    if bounds[2] - bounds[0] < 120 or bounds[3] - bounds[1] < 24:
        raise ValueError(f"red price box bounds are implausible: {bounds}")
    return bounds


def _badge_pixels(image: Image.Image) -> tuple[int, int]:
    rgb = image.convert("RGB")
    x0, x1 = round(rgb.width * .89), round(rgb.width * .985)
    orange_crop = rgb.crop((x0, round(rgb.height * .025), x1, round(rgb.height * .165)))
    teal_crop = rgb.crop((x0, round(rgb.height * .165), x1, round(rgb.height * .27)))
    orange = teal = 0
    for r, g, b in orange_crop.getdata():
        if r > 185 and 35 < g < 155 and b < 120:
            orange += 1
    for r, g, b in teal_crop.getdata():
        if r < 100 and g > 100 and b > 120:
            teal += 1
    return orange, teal


def badge_state(image: Image.Image) -> tuple[bool, bool]:
    orange, teal = _badge_pixels(image)
    return orange > 1000, teal > 500


def verify_badges(image_bytes: bytes, code: str) -> None:
    with Image.open(BytesIO(image_bytes)) as image:
        three_d, panorama = badge_state(image)
    expected = (True, code != "067V")
    if (three_d, panorama) != expected:
        raise ValueError(f"{code}: badge state {(three_d, panorama)} != expected {expected}")


def verify_location_label(image_bytes: bytes, code: str, expected_location: str) -> None:
    """Catch the known 066V leftover-prefix defect and require one text area."""
    if code != "066V":
        return
    if expected_location != "Silivri · Selimpaşa":
        raise ValueError(f"066V: unexpected approved location label {expected_location!r}")
    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    top = banner_top(image)
    price_left = red_price_left(image, top)
    pixels = image.load()
    # The original 066V label began before the common 068V-aligned x=129
    # start. This clearance band must remain plain yellow after replacement.
    stray = 0
    ink = 0
    for y in range(top, image.height):
        for x in range(96, 129):
            r, g, b = pixels[x, y]
            if max(r, g, b) < 145:
                stray += 1
        for x in range(130, price_left):
            r, g, b = pixels[x, y]
            if max(r, g, b) < 145:
                ink += 1
    if stray:
        raise ValueError(f"066V: old/duplicate label pixels remain before x=129 ({stray})")
    if ink < 100:
        raise ValueError("066V: location label area is empty")


def verify_panorama_o_asset(image_bytes: bytes) -> None:
    """Reject the geometric/halo mark for future makets; accept only centered red."""
    image = Image.open(BytesIO(image_bytes)).convert("RGBA")
    width, height = image.size
    if image.size != (200, 182):
        raise ValueError(f"Panorama O asset has unexpected size {image.size}")
    if any(image.getpixel(point)[3] != 0 for point in ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1))):
        raise ValueError("Panorama O asset outer corners must be transparent")
    red: set[tuple[int, int]] = set()
    black = 0
    for y in range(height):
        for x in range(width):
            r, g, b, a = image.getpixel((x, y))
            if a > 128 and r > 130 and g < 90 and b < 150:
                red.add((x, y))
            if a > 128 and max(r, g, b) < 35:
                black += 1
    if len(red) < 500 or black < 1000:
        raise ValueError("Panorama O asset is missing the approved black O or centered red dot")

    # The authentic center dot is a single compact red connected component.
    # This catches both a disconnected halo and an outer trace attached to the dot.
    unvisited = set(red)
    components: list[list[tuple[int, int]]] = []
    while unvisited:
        seed = unvisited.pop()
        stack = [seed]
        component = [seed]
        while stack:
            x, y = stack.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if not dx and not dy:
                        continue
                    neighbor = (x + dx, y + dy)
                    if neighbor in unvisited:
                        unvisited.remove(neighbor)
                        component.append(neighbor)
                        stack.append(neighbor)
        components.append(component)
    if len(components) != 1:
        raise ValueError(f"Panorama O asset must contain one red center-dot component, found {len(components)}")
    dot = components[0]
    bounds = (min(x for x, _ in dot), min(y for _, y in dot), max(x for x, _ in dot), max(y for _, y in dot))
    dot_width = bounds[2] - bounds[0] + 1
    dot_height = bounds[3] - bounds[1] + 1
    if len(dot) > 3000 or dot_width > 56 or dot_height > 56:
        raise ValueError(f"Panorama O asset red center dot is oversized or has an outer trace: {bounds}")
    dot_center = ((bounds[0] + bounds[2]) / 2, (bounds[1] + bounds[3]) / 2)
    image_center = (width / 2, height / 2)
    if abs(dot_center[0] - image_center[0]) > 6 or abs(dot_center[1] - image_center[1]) > 6:
        raise ValueError(f"Panorama O asset red dot is not centered: {bounds}")
    if bounds[0] < round(width * .25) or bounds[2] > round(width * .75) or bounds[1] < round(height * .25) or bounds[3] > round(height * .75):
        raise ValueError(f"Panorama O asset has red pixels outside its center dot: {bounds}")


def _price_box_fill_signature(image: Image.Image, bounds: tuple[int, int, int, int]) -> list[tuple[int, int, int]]:
    """Sample unaffected red fill near each edge, away from the price glyphs."""
    left, top, right, bottom = bounds
    width = right - left
    height = bottom - top
    points = [
        (left + round(width * fraction), top + 4)
        for fraction in (0.25, 0.5, 0.75)
    ] + [
        (left + round(width * fraction), bottom - 5)
        for fraction in (0.25, 0.5, 0.75)
    ] + [
        (left + 4, top + round(height * 0.5)),
        (right - 5, top + round(height * 0.5)),
    ]
    pixels = image.convert("RGB").load()
    return [pixels[x, y] for x, y in points]


def _region_stats(before: Image.Image, after: Image.Image, box: tuple[int, int, int, int]) -> tuple[float, float]:
    a = before.crop(box).convert("RGB")
    b = after.crop(box).convert("RGB")
    diff = ImageChops.difference(a, b)
    mean = sum(ImageStat.Stat(diff).mean) / 3
    max_channel = ImageChops.lighter(ImageChops.lighter(diff.getchannel("R"), diff.getchannel("G")), diff.getchannel("B"))
    hist = max_channel.histogram()
    count = sum(hist[25:])
    return mean, count / max(1, a.width * a.height)


def compare_preserved_regions(before_bytes: bytes, after_bytes: bytes, code: str, *,
                             allow_strip_update: bool = False,
                             allow_price_text_update: bool = False) -> dict:
    """Compare protected regions; optionally permit only price glyph changes.

    Price text changes are permitted only when the release gate has already
    proven that this portfolio's amount or currency changed in the current
    source-derived price manifest. The red box silhouette, border, fill,
    placement, photo, logo, code, badges and the rest of the strip stay
    protected by pixel comparison.
    """
    if allow_strip_update and allow_price_text_update:
        raise ValueError("strip and price-only update allowances cannot be combined")
    with Image.open(BytesIO(before_bytes)) as old_source, Image.open(BytesIO(after_bytes)) as new_source:
        old = old_source.convert("RGB")
        new = new_source.convert("RGB")
    if old.size != new.size:
        raise ValueError(f"{code}: cover dimensions changed {old.size} -> {new.size}")
    top = banner_top(old)
    width, height = old.size

    if allow_price_text_update:
        old_box = _price_box_bounds(old)
        new_box = _price_box_bounds(new)
        if any(abs(a - b) > 2 for a, b in zip(old_box, new_box)):
            raise ValueError(f"{code}: price box geometry changed {old_box} -> {new_box}")
        old_fill = _price_box_fill_signature(old, old_box)
        new_fill = _price_box_fill_signature(new, new_box)
        if any(max(abs(a - b) for a, b in zip(old_pixel, new_pixel)) > 8
               for old_pixel, new_pixel in zip(old_fill, new_fill)):
            raise ValueError(f"{code}: price box red fill changed")
        # Mask only the interior where the white price glyphs are drawn.
        # The 8px inset retains the red fill and rounded outline as protected.
        x0, y0, x1, y1 = old_box
        roi = (x0 + 8, y0 + 8, x1 - 8, y1 - 8)
        if roi[2] <= roi[0] or roi[3] <= roi[1]:
            raise ValueError(f"{code}: price box is too small for a text-only update")
        boxes = [
            (0, 0, width, roi[1]),
            (0, roi[1], roi[0], roi[3]),
            (roi[2], roi[1], width, roi[3]),
            (0, roi[3], width, height),
        ]
    else:
        # Only the yellow strip's text area may change. Logo, code, photo,
        # badges, red price box and their positions remain protected.
        strip_protected_left = 96 if code == "066V" else 129
        if allow_strip_update:
            boxes = [(0, 0, width, top), (0, top, strip_protected_left, height)]
        else:
            price_left = red_price_left(old, top)
            boxes = [(0, 0, width, top), (0, top, strip_protected_left, height),
                     (price_left, top, width, height)]
            if code == "067V":
                # The initial batch adds the verified 3D mark only; omit only that
                # approved 067V badge region from the photo comparison.
                boxes = [(0, 0, round(width * .89), top), (round(width * .98), 0, width, top),
                         (0, top, 129, height), (price_left, top, width, height)]

    details = [_region_stats(old, new, box) for box in boxes if box[2] > box[0] and box[3] > box[1]]
    mean = sum(item[0] for item in details) / len(details)
    high = max(item[1] for item in details)
    if mean > 2.5 or high > .015:
        raise ValueError(f"{code}: protected cover pixels changed (mean={mean:.3f}, high={high:.3%})")
    verify_badges(after_bytes, code)
    with Image.open(BytesIO(after_bytes)) as img:
        if code != "066V" and img.size != (1200, 675):
            raise ValueError(f"{code}: unexpected dimensions {img.size}")
        if code == "066V" and img.size != (1200, 779):
            raise ValueError(f"066V: unexpected dimensions {img.size}")
    return {"code": code, "protected_mean": round(mean, 4), "max_high_fraction": round(high, 6),
            "size": old.size, "badges": badge_state(Image.open(BytesIO(after_bytes))),
            "price_text_only": allow_price_text_update}



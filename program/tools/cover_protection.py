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


def _region_stats(before: Image.Image, after: Image.Image, box: tuple[int, int, int, int]) -> tuple[float, float]:
    a = before.crop(box).convert("RGB")
    b = after.crop(box).convert("RGB")
    diff = ImageChops.difference(a, b)
    mean = sum(ImageStat.Stat(diff).mean) / 3
    max_channel = ImageChops.lighter(ImageChops.lighter(diff.getchannel("R"), diff.getchannel("G")), diff.getchannel("B"))
    hist = max_channel.histogram()
    count = sum(hist[25:])
    return mean, count / max(1, a.width * a.height)


def compare_preserved_regions(before_bytes: bytes, after_bytes: bytes, code: str, *, allow_strip_update: bool = False) -> dict:
    with Image.open(BytesIO(before_bytes)) as old_source, Image.open(BytesIO(after_bytes)) as new_source:
        old = old_source.convert("RGB")
        new = new_source.convert("RGB")
    if old.size != new.size:
        raise ValueError(f"{code}: cover dimensions changed {old.size} -> {new.size}")
    top = banner_top(old)
    price_left = red_price_left(old, top)
    width, height = old.size
    # Only the yellow strip's text area may change. Logo, code, photo, badges,
    # red price box and their positions remain protected. 067V alone gains the
    # real 3D badge because its model has GLB floors; it has no 360 source.
    if allow_strip_update:
        boxes = [(0, 0, width, top), (0, top, 129, height)]
    else:
        boxes = [(0, 0, width, top), (0, top, 120, height), (120, top, 129, height),
                 (price_left, top, width, height)]
        if code == "067V":
            # The initial batch adds the verified 3D mark only; omit only that
            # approved 067V badge region from the photo comparison.
            boxes = [(0, 0, round(width * .89), top), (round(width * .98), 0, width, top),
                     (0, top, 120, height), (120, top, 129, height), (price_left, top, width, height)]
    details = [_region_stats(old, new, box) for box in boxes]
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
            "size": old.size, "badges": badge_state(Image.open(BytesIO(after_bytes)))}

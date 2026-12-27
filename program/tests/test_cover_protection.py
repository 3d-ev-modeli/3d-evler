import sys
import unittest
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cover_protection import badge_state, compare_preserved_regions, verify_badges
from approved_cover_renderer import render_approved_cover


def sample(code="024V", with_360=True, with_3d=True):
    image = Image.new("RGB", (1200, 675), "#6499c2")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 575, 1199, 674), fill="#feda24")
    draw.rectangle((900, 590, 1160, 655), fill="#c51b24")
    draw.ellipse((25, 600, 80, 655), fill="#050505")
    draw.ellipse((45, 620, 60, 635), fill="#c51b24")
    if with_3d:
        draw.rounded_rectangle((1080, 29, 1168, 105), radius=12, fill="#ff5932")
    if with_360:
        draw.rounded_rectangle((1075, 120, 1165, 160), radius=18, fill="#00929c")
    result = BytesIO()
    image.save(result, "JPEG", quality=100, subsampling=0)
    return result.getvalue()


class CoverProtectionTests(unittest.TestCase):
    def test_approved_badge_states(self):
        verify_badges(sample(), "024V")
        verify_badges(sample("067V", with_360=False), "067V")
        with self.assertRaises(ValueError):
            verify_badges(sample("067V"), "067V")

    def test_location_only_change_passes(self):
        before = sample()
        with Image.open(BytesIO(before)) as source:
            image = source.convert("RGB")
        draw = ImageDraw.Draw(image)
        draw.rectangle((129, 575, 887, 674), fill="#feda24")
        draw.text((131, 620), "Büyükçekmece · Güzelce · Panorama Villaları", fill="#111111")
        out = BytesIO()
        image.save(out, "JPEG", quality=100, subsampling=0)
        report = compare_preserved_regions(before, out.getvalue(), "024V")
        self.assertEqual(report["size"], (1200, 675))

    def test_price_change_is_rejected(self):
        before = sample()
        with Image.open(BytesIO(before)) as source:
            image = source.convert("RGB")
        ImageDraw.Draw(image).rectangle((1070, 580, 1199, 665), fill="#feda24")
        out = BytesIO()
        image.save(out, "JPEG", quality=100, subsampling=0)
        with self.assertRaises(ValueError):
            compare_preserved_regions(before, out.getvalue(), "024V")

    def test_photo_or_badge_change_is_rejected(self):
        before = sample()
        with Image.open(BytesIO(before)) as source:
            image = source.convert("RGB")
        ImageDraw.Draw(image).rectangle((200, 180, 450, 380), fill="#ffffff")
        out = BytesIO()
        image.save(out, "JPEG", quality=100, subsampling=0)
        with self.assertRaises(ValueError):
            compare_preserved_regions(before, out.getvalue(), "024V")

    def test_updater_price_render_keeps_protected_art_and_currency(self):
        before = sample("080D")
        after, metrics = render_approved_cover(
            before, "080D", "Beylikdüzü · Adnan Kahveci · Kalekent 2 · 3+1 Satılık Daire",
            260000, "USD", update_price=True)
        report = compare_preserved_regions(before, after, "080D", allow_strip_update=True)
        self.assertEqual(metrics["price_text"], "260.000 USD")
        self.assertEqual(report["badges"], (True, True))

    def test_067v_updates_do_not_invent_360_badge(self):
        before = sample("067V", with_360=False)
        after, metrics = render_approved_cover(
            before, "067V", "Silivri · Selimpaşa · 5+2 Satılık Villa",
            11150000, "TRY", update_price=True)
        report = compare_preserved_regions(before, after, "067V", allow_strip_update=True)
        self.assertEqual(metrics["price_text"], "11.150.000 TL")
        self.assertEqual(report["badges"], (True, False))


if __name__ == "__main__":
    unittest.main()

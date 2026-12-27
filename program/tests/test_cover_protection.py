import sys
import unittest
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cover_protection import badge_state, compare_preserved_regions, verify_badges, verify_location_label, verify_panorama_o_asset
from approved_cover_renderer import _band_top, _price_box_bounds, cover_location, render_approved_cover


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
    def test_066v_renderer_clears_legacy_prefix_before_replacing_label(self):
        before = sample("066V")
        with Image.open(BytesIO(before)) as source:
            image = source.convert("RGB")
        ImageDraw.Draw(image).text((99, 620), "Si", fill="#111111")
        legacy = BytesIO()
        image.save(legacy, "JPEG", quality=100, subsampling=0)
        after, metrics = render_approved_cover(
            legacy.getvalue(), "066V", "Silivri · Selimpaşa · 3+2 Satılık Villa")
        self.assertEqual(metrics["location"], "Silivri · Selimpaşa")
        self.assertEqual(metrics["clear_text_left"], 96)
        self.assertEqual(metrics["text_left"], 129)
        verify_location_label(after, "066V", metrics["location"])

        with Image.open(BytesIO(after)) as source:
            duplicate = source.convert("RGB")
        ImageDraw.Draw(duplicate).text((99, 620), "Si", fill="#111111")
        bad = BytesIO()
        duplicate.save(bad, "JPEG", quality=100, subsampling=0)
        with self.assertRaises(ValueError):
            verify_location_label(bad.getvalue(), "066V", "Silivri · Selimpaşa")

    def test_future_panorama_o_asset_has_center_dot_without_outer_red_trace(self):
        asset = Path(__file__).resolve().parents[1] / "media" / "panorama-o-nunito-approved.png"
        verify_panorama_o_asset(asset.read_bytes())
        image = Image.open(asset).convert("RGBA")
        image.putpixel((4, 4), (197, 27, 36, 255))
        bad = BytesIO()
        image.save(bad, "PNG")
        with self.assertRaises(ValueError):
            verify_panorama_o_asset(bad.getvalue())

    def test_future_panorama_o_asset_rejects_outer_red_trace_even_inside_center_zone(self):
        asset = Path(__file__).resolve().parents[1] / "media" / "panorama-o-nunito-approved.png"
        image = Image.open(asset).convert("RGBA")
        # This detached red mark remains inside the old broad center bounding box,
        # so a bounding-box-only test would miss the extra/halo component.
        image.putpixel((140, 90), (197, 27, 36, 255))
        bad = BytesIO()
        image.save(bad, "PNG")
        with self.assertRaisesRegex(ValueError, "one red center-dot component"):
            verify_panorama_o_asset(bad.getvalue())

    def test_future_panorama_o_asset_rejects_connected_outer_red_trace(self):
        asset = Path(__file__).resolve().parents[1] / "media" / "panorama-o-nunito-approved.png"
        image = Image.open(asset).convert("RGBA")
        for x in range(124, 151):
            image.putpixel((x, 91), (197, 27, 36, 255))
        bad = BytesIO()
        image.save(bad, "PNG")
        with self.assertRaisesRegex(ValueError, "oversized or has an outer trace"):
            verify_panorama_o_asset(bad.getvalue())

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

    def test_verified_price_text_change_passes_without_changing_box(self):
        def with_price(label):
            image = Image.open(BytesIO(sample())).convert("RGB")
            draw = ImageDraw.Draw(image)
            draw.text((1030, 622), label, fill="#ffffff", anchor="mm")
            out = BytesIO()
            image.save(out, "JPEG", quality=100, subsampling=0)
            return out.getvalue()

        before = with_price("31.500.000 TL")
        after = with_price("31.400.000 TL")
        report = compare_preserved_regions(
            before, after, "076V", allow_price_text_update=True)
        self.assertTrue(report["price_text_only"])
        self.assertEqual(report["badges"], (True, True))

    def test_price_only_mode_rejects_price_box_geometry_or_fill_changes(self):
        before = Image.open(BytesIO(sample())).convert("RGB")
        draw = ImageDraw.Draw(before)
        draw.text((1030, 622), "31.500.000 TL", fill="#ffffff", anchor="mm")
        moved = before.copy()
        draw_moved = ImageDraw.Draw(moved)
        draw_moved.rectangle((900, 590, 1160, 655), fill="#feda24")
        draw_moved.rectangle((910, 590, 1170, 655), fill="#c51b24")
        draw_moved.text((1040, 622), "31.400.000 TL", fill="#ffffff", anchor="mm")
        moved_bytes = BytesIO()
        moved.save(moved_bytes, "JPEG", quality=100, subsampling=0)
        before_bytes = BytesIO()
        before.save(before_bytes, "JPEG", quality=100, subsampling=0)
        with self.assertRaises(ValueError):
            compare_preserved_regions(
                before_bytes.getvalue(), moved_bytes.getvalue(), "076V",
                allow_price_text_update=True)

        recolored = before.copy()
        ImageDraw.Draw(recolored).rounded_rectangle(
            (900, 590, 1160, 655), radius=8, fill="#b80f1e")
        ImageDraw.Draw(recolored).text((1030, 622), "31.400.000 TL",
                                       fill="#ffffff", anchor="mm")
        recolored_bytes = BytesIO()
        recolored.save(recolored_bytes, "JPEG", quality=100, subsampling=0)
        with self.assertRaises(ValueError):
            compare_preserved_regions(
                before_bytes.getvalue(), recolored_bytes.getvalue(), "076V",
                allow_price_text_update=True)

    def test_price_only_mode_rejects_photo_change(self):
        before = Image.open(BytesIO(sample())).convert("RGB")
        ImageDraw.Draw(before).text((1030, 622), "31.500.000 TL",
                                    fill="#ffffff", anchor="mm")
        after = before.copy()
        ImageDraw.Draw(after).rectangle((200, 180, 450, 380), fill="#ffffff")
        ImageDraw.Draw(after).rectangle((910, 600, 1150, 645), fill="#c51b24")
        ImageDraw.Draw(after).text((1030, 622), "31.400.000 TL",
                                   fill="#ffffff", anchor="mm")
        old_bytes, new_bytes = BytesIO(), BytesIO()
        before.save(old_bytes, "JPEG", quality=100, subsampling=0)
        after.save(new_bytes, "JPEG", quality=100, subsampling=0)
        with self.assertRaises(ValueError):
            compare_preserved_regions(
                old_bytes.getvalue(), new_bytes.getvalue(), "076V",
                allow_price_text_update=True)

    def test_price_change_is_rejected_without_verified_price_allowance(self):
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
        report = compare_preserved_regions(before, after, "080D", allow_price_text_update=True)
        before_image = Image.open(BytesIO(before)).convert("RGB")
        after_image = Image.open(BytesIO(after)).convert("RGB")
        self.assertEqual(metrics["price_text"], "260.000 USD")
        self.assertEqual(metrics["price_box"], _price_box_bounds(
            before_image, _band_top(before_image)))
        self.assertEqual(metrics["price_box"], _price_box_bounds(
            after_image, _band_top(after_image)))
        self.assertTrue(report["price_text_only"])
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


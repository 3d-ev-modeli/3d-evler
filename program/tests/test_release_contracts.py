import unittest

from release_contracts import (
    CANCELLED_INFO_DRUM_ROUTE,
    extract_ticker_groups,
    verify_cancelled_pilot_isolated,
    verify_price_record,
    verify_same_active_scope,
    verify_ticker_groups,
)


class ActivePortfolioContractTests(unittest.TestCase):
    def test_unchanged_active_scope_is_not_hardcoded_to_thirteen(self):
        verify_same_active_scope(
            [{"code": "024V"}, {"code": "080D"}],
            [{"code": "080D"}, {"code": "024V"}],
        )

    def test_active_scope_addition_or_removal_requires_separate_release(self):
        with self.assertRaisesRegex(ValueError, "separately reviewed scope-change release"):
            verify_same_active_scope([{"code": "024V"}], [{"code": "024V"}, {"code": "065V"}])
        with self.assertRaisesRegex(ValueError, "separately reviewed scope-change release"):
            verify_same_active_scope([{"code": "024V"}, {"code": "065V"}], [{"code": "024V"}])

    def test_duplicate_or_invalid_codes_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            verify_same_active_scope([{"code": "024V"}], [{"code": "024V"}, {"code": "024V"}])
        with self.assertRaisesRegex(ValueError, "invalid"):
            verify_same_active_scope([{"code": "024V"}], [{"code": "24V"}])

    def test_080d_value_can_change_only_as_usd_source_data(self):
        verify_price_record("080D", 260000, "USD")
        verify_price_record("080D", 265000, "USD")
        with self.assertRaisesRegex(ValueError, "must remain USD"):
            verify_price_record("080D", 265000, "TRY")
        with self.assertRaises(ValueError):
            verify_price_record("080D", 0, "USD")

    def test_both_ticker_groups_match_manifest_including_order(self):
        item = {
            "code": "071V",
            "caption": "Silivri · Cumhuriyet · 5+1 Satılık Villa",
            "shareTitle": "SATILIK 5+1 MÜSTAKİL VİLLA",
            "shareDescription": "400m2 arsa alanı\nMuhteşem deniz manzarası\nEbeveyn banyosu",
        }
        values = [item["caption"], item["shareTitle"], *item["shareDescription"].splitlines()]
        group = "".join(f'<span class="infoTickerText">{value}</span>' for value in values)
        page = f'<div id="infoTicker"><div class="infoTickerGroup">{group}</div><div class="infoTickerGroup">{group}</div></div>'
        verify_ticker_groups(page, item)
        self.assertEqual(extract_ticker_groups(page), [values, values])

    def test_stale_or_removed_detail_in_either_ticker_group_fails(self):
        item = {
            "code": "071V",
            "caption": "Silivri · Cumhuriyet · 5+1 Satılık Villa",
            "shareTitle": "SATILIK 5+1 MÜSTAKİL VİLLA",
            "shareDescription": "Muhteşem deniz manzarası\nEbeveyn banyosu",
        }
        expected = [item["caption"], item["shareTitle"], *item["shareDescription"].splitlines()]
        good = "".join(f'<span class="infoTickerText">{line}</span>' for line in expected)
        bad_lines = [*expected]
        bad_lines[-1] = "Kaliteli malzeme ve işçilik"
        bad = "".join(f'<span class="infoTickerText">{line}</span>' for line in bad_lines)
        page = f'<div class="infoTickerGroup">{good}</div><div class="infoTickerGroup">{bad}</div>'
        with self.assertRaisesRegex(ValueError, "group 2 differs"):
            verify_ticker_groups(page, item)

    def test_missing_duplicate_ticker_group_fails(self):
        item = {"code": "024V", "caption": "İlçe · Mahalle", "shareTitle": "Satılık Villa", "shareDescription": "Özellik"}
        page = '<div class="infoTickerGroup"><span class="infoTickerText">İlçe · Mahalle</span></div>'
        with self.assertRaisesRegex(ValueError, "expected two duplicated"):
            verify_ticker_groups(page, item)

    def test_cancelled_drum_route_cannot_become_customer_route_or_link(self):
        self.assertEqual(CANCELLED_INFO_DRUM_ROUTE, "test-068v-info-drum-pilot-20261227.html")
        verify_cancelled_pilot_isolated("program/share/ref-068v-20261209.html", "<html>current customer</html>")
        with self.assertRaisesRegex(ValueError, "listed as an active share route"):
            verify_cancelled_pilot_isolated("program/share/" + CANCELLED_INFO_DRUM_ROUTE, "<html></html>")
        with self.assertRaisesRegex(ValueError, "referenced by a customer page"):
            verify_cancelled_pilot_isolated("program/share/ref-068v-20261209.html", CANCELLED_INFO_DRUM_ROUTE)


if __name__ == "__main__":
    unittest.main()

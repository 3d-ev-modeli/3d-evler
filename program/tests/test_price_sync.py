import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from price_sync import plan

class PriceSyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        cfg = self.root / "program/config"
        cfg.mkdir(parents=True)
        self.config = {"villas":{"ref-0998d":{"ref":"0998d","driveFolderId":"test","sharePath":"./share/old.html","floors":{"zemin.glb":{"panoramas":[{"id":"test"}]}}}}}
        self.links = {"prices":{"998d":"1000000"},"videos":{"998d":"video"},"webVideos":{"998d":"./media/test.mp4"},"details":{"998d":"detail"},"locations":{"998d":"location"}}
        (cfg / "portfolios.json").write_text(json.dumps(self.config))
        (cfg / "video-links.json").write_text(json.dumps(self.links))

    def run_plan(self, prices):
        return plan(None, self.root, {"prices": prices}, "https://example.com", "font")

    @patch("price_sync.refresh_other_covers")
    def test_unchanged(self, refresh):
        self.assertEqual(self.run_plan({"998d":"1.000.000"}), ({}, []))
        refresh.assert_not_called()

    @patch("price_sync.refresh_other_covers")
    def test_changed_preserves_other_links_and_model_config(self, refresh):
        pending, refs = self.run_plan({"998d":"1200000"})
        self.assertEqual(refs, ["0998d"])
        refresh.assert_called_once()
        updated = json.loads(pending["program/config/video-links.json"])
        self.assertEqual(updated, {**self.links, "prices":{"998d":"1200000"}})
        self.assertEqual(json.loads(pending["program/config/portfolios.json"]), self.config)
        self.assertEqual(set(pending), {"program/config/portfolios.json","program/config/video-links.json"})

    @patch("price_sync.refresh_other_covers")
    def test_missing_row_preserves_existing_price(self, refresh):
        self.assertEqual(self.run_plan({}), ({}, []))
        refresh.assert_not_called()

    @patch("price_sync.refresh_other_covers")
    def test_invalid_price_rejected(self, refresh):
        self.assertEqual(self.run_plan({"998d":"invalid"}), ({}, []))

        refresh.assert_not_called()


    def test_cancelled_portfolio(self):
        pending, refs = plan(None, self.root, {
            "prices": {"998d": ""},
            "statuses": {"998d": "Iptal"}
        }, "https://example.com", "font")
        result = json.loads(pending["program/config/video-links.json"])
        self.assertEqual(result["statuses"]["998d"], "Iptal")
        self.assertEqual(refs, [])

if __name__ == "__main__":
    unittest.main()



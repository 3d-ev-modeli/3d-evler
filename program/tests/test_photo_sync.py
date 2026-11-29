import json
import test_price_sync
from price_sync import plan
import unittest

class PhotoSyncTest(unittest.TestCase):

    def setUp(self):
        fixture = test_price_sync.PriceSyncTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root = fixture.root
        self.links = fixture.links
        self.path = self.root / "program/config/video-links.json"

    def sync(self, photos):
        pending, refs = plan(
            None, self.root,
            {"prices": {}, "photos": photos},
            "https://example.com", "font"
        )
        return json.loads(pending.get(
            "program/config/video-links.json",
            self.path.read_bytes()
        ))

    def test_photo_add(self):
        url = "https://example.com/photo.jpg"
        result = self.sync({"998d": url})
        self.assertEqual(result["photos"]["998d"], url)

    def test_photo_change(self):
        self.links["photos"] = {"998d": "https://example.com/old.jpg"}
        self.path.write_text(json.dumps(self.links))
        result = self.sync({"998d": "https://example.com/new.jpg"})
        self.assertEqual(result["photos"]["998d"],
                         "https://example.com/new.jpg")

    def test_photo_remove(self):
        self.links["photos"] = {"998d": "https://example.com/photo.jpg"}
        self.path.write_text(json.dumps(self.links))
        result = self.sync({"998d": ""})
        self.assertNotIn("998d", result["photos"])

    def test_missing_photo_preserved(self):
        self.links["photos"] = {"998d": "https://example.com/photo.jpg"}
        self.path.write_text(json.dumps(self.links))
        self.assertEqual(self.sync({}), self.links)

    def test_other_data_preserved(self):
        result = self.sync({"998d": "https://example.com/photo.jpg"})
        result.pop("photos")
        self.assertEqual(result, self.links)



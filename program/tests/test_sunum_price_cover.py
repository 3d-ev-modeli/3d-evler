import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from sunum_price_cover import prepare_price_covers, price_text, MARKER

class PriceCoverTest(unittest.TestCase):
    def test_price_format(self):
        self.assertEqual(price_text(22000000,"TRY"),"22.000.000 TL")
        for value in (0,-1,None,True):
            with self.assertRaises(ValueError):
                price_text(value,"TRY")

    def test_new_price_new_cover_source_unchanged(self):
        with TemporaryDirectory() as directory:
            root=Path(directory); config=root/"program/config"; media=root/"program/sunum/075v/media"
            config.mkdir(parents=True); media.mkdir(parents=True)
            source=media/"real.jpg"; Image.new("RGB",(360,640),(41,80,100)).save(source)
            original=source.read_bytes(); page=media.parent/"index.html"
            body=MARKER+'\n<meta property="og:image" content="https://example.test/real.jpg">\n<script id="portfolio-data" type="application/json">'+json.dumps({"ref":"075V","photos":[["real.jpg","real"]]})+'</script>'
            (config/"video-links.json").write_text('{"statuses":{}}')
            prices=config/"portfolio-prices.json"; outputs=[]
            for price in (22000000,22500000):
                page.write_text(body,encoding="utf-8")
                prices.write_text(json.dumps({"prices":{"075V":price},"currencies":{"075V":"TRY"}}))
                self.assertEqual(prepare_price_covers(root),1)
                new=next(media.glob(f"whatsapp-cover-v1-try-{price}-*.jpg"))
                self.assertIn(new.name,page.read_text(encoding="utf-8")); self.assertIn('"real.jpg"',page.read_text(encoding="utf-8"))
                with Image.open(new) as im: self.assertEqual(im.size,(360,640))
                self.assertEqual(source.read_bytes(),original); outputs.append(new.read_bytes())
            self.assertNotEqual(*outputs)
            page.write_text(body,encoding="utf-8"); prices.write_text('{"prices":{},"currencies":{}}')
            self.assertEqual(prepare_price_covers(root),0)
            self.assertEqual(page.read_text(encoding="utf-8"),body)

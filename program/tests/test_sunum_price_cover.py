import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from sunum_price_cover import prepare_price_covers, price_text, MARKER

class PriceCoverTest(unittest.TestCase):
    def test_price_format(self):
        self.assertEqual(price_text(22000000,"TRY"),"22.000.000 TL")
        for value in (0,-1,None,True):
            with self.assertRaises(ValueError):
                price_text(value,"TRY")

    def test_price_updates_social_title_without_image_edits(self):
        with TemporaryDirectory() as directory:
            root=Path(directory); config=root/"program/config"; media=root/"program/sunum/075v/media"
            config.mkdir(parents=True); media.mkdir(parents=True)
            source=media/"real.jpg"; source.write_bytes(b"not modified")
            original=source.read_bytes(); page=media.parent/"index.html"
            title="075V · Silivri Çanta Sancaktepe · 6+2 Müstakil Villa"
            body=MARKER+'\n<title>'+title+'</title>\n<meta property="og:title" content="'+title+'">\n<meta name="twitter:title" content="'+title+'">\n<meta property="og:image" content="https://example.test/real.jpg">\n<script id="portfolio-data" type="application/json">'+json.dumps({"ref":"075V","photos":[["real.jpg","real"]]})+'</script>'
            (config/"video-links.json").write_text('{"statuses":{}}')
            prices=config/"portfolio-prices.json"; page.write_text(body, encoding="utf-8")
            for price in (22000000,22500000):
                prices.write_text(json.dumps({"prices":{"075V":price},"currencies":{"075V":"TRY"}}))
                self.assertEqual(prepare_price_covers(root),1)
                text=page.read_text(encoding="utf-8")
                self.assertEqual(text.count(title+" · "+price_text(price,"TRY")),2)
                self.assertIn("<title>"+title+"</title>",text)
                self.assertIn('content="https://example.test/real.jpg"',text)
                self.assertEqual(source.read_bytes(),original)
                self.assertEqual(len(list(media.glob("*"))),1)
            self.assertNotIn("22.000.000 TL",page.read_text(encoding="utf-8"))
            page.write_text(body,encoding="utf-8"); prices.write_text('{"prices":{},"currencies":{}}')
            self.assertEqual(prepare_price_covers(root),0)
            self.assertEqual(page.read_text(encoding="utf-8"),body)
            variant=root/"program/sunum/075v-firdevs/index.html"
            variant.parent.mkdir(parents=True)
            variant.write_text(body,encoding="utf-8")
            prices.write_text(json.dumps({"prices":{"075V":22000000},"currencies":{"075V":"TRY"}}))
            self.assertEqual(prepare_price_covers(root),2)
            self.assertEqual(page.read_text(encoding="utf-8"),variant.read_text(encoding="utf-8"))

    def test_mobile_only_price_isolated(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            config=root/"program/config"
            config.mkdir(parents=True)
            (config/"portfolio-prices.json").write_text(json.dumps({"prices":{"075V":22000000},"currencies":{"075V":"TRY"}}))
            mobile=config/"mobile-prices.json"
            (config/"video-links.json").write_text('{"statuses":{}}')
            pages=[]
            for slug,ref,source in (("075v","075V",None),("018d","018D","mobile"),("018d-firdevs","018D","mobile")):
                p=root/"program/sunum"/slug/"index.html"
                p.parent.mkdir(parents=True)
                title=ref+" Property"
                data={"ref":ref}
                if source:data["priceSource"]=source
                p.write_text(MARKER+'\n<title>'+title+'</title>\n<meta property="og:title" content="'+title+'">\n<meta name="twitter:title" content="'+title+'">\n<script id="portfolio-data" type="application/json">'+json.dumps(data)+'</script>',encoding="utf8")
                pages.append(p)
            for price in (9000000,9100000):
                mobile.write_text(json.dumps({"prices":{"018D":price},"currencies":{"018D":"TRY"}}))
                self.assertEqual(prepare_price_covers(root),3)
                self.assertIn("22.000.000 TL",pages[0].read_text(encoding="utf8"))
                for p in pages[1:]:
                    self.assertIn(price_text(price,"TRY"),p.read_text(encoding="utf8"))
                    self.assertNotIn("22.000.000 TL",p.read_text(encoding="utf8"))

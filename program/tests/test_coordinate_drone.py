import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).parents[1] / 'tools'))
from video_links import maps_url, extract_video_links, published_links
from price_sync import plan
import test_video_links as fixtures
from test_video_links import row
import zipfile

class CoordinateDroneTests(unittest.TestCase):
    def test_maps_validation(self):
        for value in ('', None, 'note', '91,28', '41,181', 'NaN,28', 'Infinity,28', '41,28,9', 'https://example.com'):
            self.assertEqual(maps_url(value), '')
        self.assertEqual(maps_url(' 41.0123, 28.5678 '), 'https://www.google.com/maps/search/?api=1&query=41.0123%2C28.5678')
        self.assertTrue(maps_url('0,0'))

    def test_coordinate_precedence_inline_strings_and_drone(self):
        fixture = fixtures.VideoLinksTests()
        try:
            source = fixture.workbook(row(2, 'villa064', location='https://example.com/old', price='25000000'), row(2, '998', location='https://example.com/old-d'))
            raw = io.BytesIO(source.read_bytes())
            with zipfile.ZipFile(raw) as archive:
                files = {n: archive.read(n) for n in archive.namelist()}
            for i, coord in ((1, '41.0123,28.5678'), (2, 'invalid')):
                name = f'xl/worksheets/sheet{i}.xml'
                s = files[name].decode()
                s = s.replace('</row>', '<c r="F1" t="inlineStr"><is><t>Koordinat</t></is></c><c r="G1" t="inlineStr"><is><t>Drone</t></is></c></row>', 1)
                at = s.rindex('</row>')
                s = s[:at] + f'<c r="F2" t="inlineStr"><is><t>{coord}</t></is></c><c r="G2" t="inlineStr"><is><t>https://example.com/drone-{i}</t></is></c>' + s[at:]
                files[name] = s.encode()
            with zipfile.ZipFile(source, 'w') as archive:
                for name, data in files.items(): archive.writestr(name, data)
            data = extract_video_links(source)
            self.assertEqual(data['locations'], {'64v': maps_url('41.0123,28.5678'), '998d': ''})
            self.assertEqual(data['drones'], {'64v': 'https://example.com/drone-1', '998d': 'https://example.com/drone-2'})
            self.assertEqual(set(published_links(data, {'villas': {'ref-064v': {'ref': '064v'}}})['drones']), {'64v'})
        finally:
            fixture.doCleanups()

    @patch('price_sync.refresh_other_covers')
    def test_link_only_sync_removes_blank_and_preserves_models_and_videos(self, refresh):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); cfg = root / 'program/config'; cfg.mkdir(parents=True)
            config = {'villas': {'ref-064v': {'ref': '064v'}, 'ref-0998d': {'ref': '0998d'}}}
            links = {'prices': {}, 'locations': {'64v': 'old', '998d': 'old'}, 'photos': {'64v': 'photo'}, 'videos': {'64v': 'video'}, 'webVideos': {'64v': './media/video.mp4'}}
            (cfg/'portfolios.json').write_text(json.dumps(config)); (cfg/'video-links.json').write_text(json.dumps(links))
            catalog = {'prices': {}, 'locations': {'64v': maps_url('41,28'), '998d': ''}, 'drones': {'64v': 'https://example.com/drone', '999v': 'https://example.com/private'}}
            pending, refs = plan(None, root, catalog, '', '')
            result = json.loads(pending['program/config/video-links.json'])
            self.assertEqual(result['locations'], {'64v': maps_url('41,28')})
            self.assertEqual(result['drones'], {'64v': 'https://example.com/drone'})
            for field in ('photos', 'videos', 'webVideos'): self.assertEqual(result[field], links[field])
            self.assertEqual(set(pending), {'program/config/video-links.json'})
            self.assertEqual(refs, [])
            refresh.assert_not_called()

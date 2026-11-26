import unittest, sys, tempfile, json, os, subprocess, time, urllib.request, socket
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from catalog import photo_catalog,MEDIA

class TestMainAndMedia(unittest.TestCase):
    def test_real_photo_sources_and_credits(self):
        media=photo_catalog()
        self.assertGreaterEqual(len(media),8)
        for key, item in media.items():
            self.assertTrue(item['source'].startswith('https://'))
            self.assertTrue(item['original_src'].startswith('https://'))
            self.assertTrue(item['credit'])
            self.assertNotIn('placeholder',item['original_src'])
    def test_gallery_has_a_navigation_link(self):
        html=(ROOT/'static/index.html').read_text()
        js=(ROOT/'static/app.js').read_text()
        self.assertIn('data-page="gallery"',html)
        self.assertIn('function gallery()',js)
        self.assertIn('See original photograph',js)
        self.assertIn('data-real-photo',js)
    def test_main_has_chrome_launch_and_no_browser_option(self):
        code=(ROOT/'main.py').read_text()
        server=(ROOT/'app.py').read_text()
        self.assertIn('from app import main',code)
        self.assertIn('--no-browser',server)
        self.assertIn('open_local_browser',server)
    def test_local_override_preserves_credit(self):
        photos=ROOT/'static/assets/pictures'
        local=photos/'glamping.webp'
        self.assertFalse(local.exists(),'Test requires clean photo directory')
        try:
            local.write_bytes(b'test image placeholder bytes not for release')
            item=photo_catalog()['glamping']
            self.assertTrue(item['is_local'])
            self.assertEqual(item['src'],'/static/assets/pictures/glamping.webp')
            self.assertIn('Sumiran',item['credit'])
        finally:
            local.unlink(missing_ok=True)

if __name__=='__main__':unittest.main()

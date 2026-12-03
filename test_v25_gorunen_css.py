"""Regresyon: CSS kodları sayfa metni olarak yazdırılmamalı."""
import re
import unittest
from pathlib import Path
import tinycss2
from atlas_mobil import MOBILE_CSS, mobil_css

class TestCSSYansimasi(unittest.TestCase):
    def test_sadece_style_etiketi(self):
        self.assertTrue(MOBILE_CSS.startswith('<style>'))
        self.assertTrue(MOBILE_CSS.rstrip().endswith('</style>'))
        self.assertEqual(mobil_css(), MOBILE_CSS)
        self.assertNotIn('madran.net', MOBILE_CSS)
        self.assertNotIn('/*', MOBILE_CSS)
        self.assertNotIn('*/', MOBILE_CSS)

    def test_mobil_css_markdowna_gonderilmez(self):
        app = (Path(__file__).parent/'app.py').read_text(encoding='utf-8')
        self.assertIn('st.html(mobil_css())', app)
        self.assertIn('st.markdown(ortak_kontrol_css(), unsafe_allow_html=True)', app)
        self.assertNotIn('st.markdown(ortak_kontrol_css() + mobil_css()', app)
        self.assertEqual(app.count('st.html(mobil_css())'),1)

    def test_yalnizca_mobil_boyutlarda_etki(self):
        css = MOBILE_CSS.removeprefix('<style>').removesuffix('</style>')
        rules = tinycss2.parse_stylesheet(css,skip_comments=True,skip_whitespace=True)
        self.assertEqual(len(rules),2)
        self.assertTrue(all(r.type == 'at-rule' and r.at_keyword == 'media' for r in rules))
        queries = [tinycss2.serialize(r.prelude) for r in rules]
        self.assertTrue(any('900px' in q for q in queries))
        self.assertTrue(any('600px' in q for q in queries))
        self.assertTrue(all('max-width' in q for q in queries))

if __name__ == '__main__':
    unittest.main()

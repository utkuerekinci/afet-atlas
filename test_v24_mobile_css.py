"""v24: Mobil CSS'in masaüstü görünümüne müdahale etmediğini doğrula."""
from pathlib import Path
import unittest
from atlas_mobil import MOBILE_CSS


class TestMobilCSS(unittest.TestCase):
    def test_filtre_sayisi_ve_kaydirma(self):
        self.assertIn('repeat(6, minmax(174px, 174px))', MOBILE_CSS)
        self.assertIn('repeat(4, minmax(168px, 168px))', MOBILE_CSS)
        self.assertIn('overflow-x: auto !important', MOBILE_CSS)
        self.assertIn('Filtreleri görmek için sağa kaydır', MOBILE_CSS)

    def test_yalnizca_mobil_media(self):
        import tinycss2
        rules = [x for x in tinycss2.parse_stylesheet(MOBILE_CSS.replace('<style>','').replace('</style>',''), skip_comments=True, skip_whitespace=True) if x.type != 'error']
        self.assertTrue(rules)
        self.assertTrue(all(x.type == 'at-rule' and x.at_keyword.lower() == 'media' for x in rules))
        for r in rules:
            query = tinycss2.serialize(r.prelude)
            self.assertTrue('max-width' in query)
            self.assertTrue('900px' in query or '600px' in query)

    def test_harita_yakinlastirmaya_dokunulmaz(self):
        self.assertNotIn('translate(13px,-565px)', MOBILE_CSS)
        self.assertNotIn('height: 420px', MOBILE_CSS)


if __name__ == '__main__':
    unittest.main()

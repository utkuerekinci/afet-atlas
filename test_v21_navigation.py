"""Afet Atlas v21: modüller kaybolmadan taşındı mı ve yönlendirme doğru mu?

Çalıştırma: python -m unittest -v test_v21_navigation
Gerçek tarayıcı/Ws testi değildir.
"""
from __future__ import annotations
import ast
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent


class FakePage:
    def __init__(self, handler, title, url_path, default=False):
        self.handler = handler
        self.title = title
        self.url_path = url_path
        self.default = default


class FakeStreamlit:
    def __init__(self, active='Genel Bakış'):
        self.session_state = {'secilen_il': 'Ankara'}
        self.active = active
        self.switched = []

    Page = FakePage

    def navigation(self, pages, position='sidebar'):
        assert position == 'hidden'
        return next(x for x in pages if x.title == self.active)

    def switch_page(self, page):
        self.switched.append(page.title)


class NavigationTests(unittest.TestCase):
    def test_all_routes_defined_and_navigation(self):
        app = (BASE / 'app.py').read_text(encoding='utf8')
        snippet = app.split('# ---------- v21:', 1)[1].split('# Masaüstünde yatay navigasyon', 1)[0]
        fake = FakeStreamlit('Afet Analizi')
        env = {'st': fake}
        exec('# ---------- v21:' + snippet, env)
        self.assertEqual(len(env['PAGES']), 9)
        self.assertEqual(env['module'], 'Afet Analizi')
        self.assertEqual(fake.session_state['secilen_il'], 'Ankara')
        self.assertEqual(fake.session_state['v34_bolum'], 'Afet Analizi')
        self.assertEqual(len({p.url_path for p in env['PAGES'].values()}), 9)
        self.assertTrue(env['PAGES']['Genel Bakış'].default)
        self.assertFalse(env['PAGES']['Afet Analizi'].default)
        env['_atlas_menu_sec']('Genel Bakış')
        self.assertEqual(fake.switched[-1], 'Genel Bakış')
        env['git_modul']('Yaşam Kalitesi')
        self.assertEqual(fake.switched[-1], 'Yaşam Kalitesi')
        self.assertEqual(fake.session_state['secilen_il'], 'Ankara')

    def test_page_modules_and_legacy_are_distinct(self):
        app = (BASE / 'app.py').read_text(encoding='utf8')
        home = (BASE / 'atlas_sayfalar' / 'genel_bakis.py').read_text(encoding='utf8')
        disaster = (BASE / 'atlas_sayfalar' / 'afet_analizi.py').read_text(encoding='utf8')
        self.assertIn('def render(', home)
        self.assertIn('home_filter_row', home)
        self.assertIn("ortak_harita(geo,layer_data", home)
        self.assertIn("key='v36_disaster'", disaster)
        self.assertIn('dis_dashboard(geo,depremler,illers,eslesenler)', disaster)
        self.assertIn('def _render_legacy_page(module: str)', app)
        self.assertNotIn('_atlas_page_mount = st.empty()', app)
        self.assertIn('_selected_page.run()', app)
        self.assertIn('st.navigation(', app)

    def test_panel_switch_uses_native_navigation(self):
        ui = (BASE / 'atlas_ui.py').read_text(encoding='utf8')
        self.assertIn("st.switch_page(pages[target])", ui)
        self.assertIn("st.session_state['_atlas_zoom_city'] = True", ui)

    def test_all_python_files_parse(self):
        for file in BASE.rglob('*.py'):
            if '__pycache__' in file.parts:
                continue
            with self.subTest(file=file.name):
                ast.parse(file.read_text(encoding='utf8'), filename=str(file))


if __name__ == '__main__':
    unittest.main()

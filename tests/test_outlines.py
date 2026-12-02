# SPDX-License-Identifier: GPL-3.0-only
"""Dark tile outlines survive app regeneration and disappear in light mode."""
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from pixel_monochrome.auto_themer import retemplate_app_icon
from pixel_monochrome.extractor import MaterialPalette
from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS
from pixel_monochrome.shapes import SUPPORTED_SHAPES, get_app_template
from pixel_monochrome.theme_builder import apply_palette, build_theme


class DarkOutlineTest(unittest.TestCase):
    def setUp(self):
        self.dark = MaterialPalette((55, 90, 175), dark_mode=True)
        self.light = MaterialPalette((55, 90, 175), dark_mode=False)

    def icon(self, shape='pebble'):
        return get_app_template(shape).format(glyph=APP_GLYPHS['terminal'])

    def test_all_shapes_have_a_single_faint_dark_outline(self):
        for shape in SUPPORTED_SHAPES:
            with self.subTest(shape=shape):
                svg = apply_palette(self.icon(shape), self.dark)
                container = ET.fromstring(svg)[0]
                self.assertEqual(container.get('stroke'), self.dark.glyph_hex)
                self.assertEqual(container.get('stroke-width'), '4')
                self.assertEqual(container.get('stroke-opacity'), '0.10')
                self.assertEqual(svg.count('stroke-opacity="0.10"'), 1)
                repeated = apply_palette(svg, self.dark)
                self.assertEqual(ET.tostring(ET.fromstring(repeated)), ET.tostring(ET.fromstring(svg)))

    def test_syncing_shapes_keeps_outline_and_light_mode_removes_it(self):
        dark = apply_palette(self.icon(), self.dark)
        synced = retemplate_app_icon(dark, 'teardrop', self.dark)
        self.assertEqual(ET.fromstring(synced)[0].get('stroke-opacity'), '0.10')
        light = retemplate_app_icon(synced, 'circle', self.light,
                                   {'container': self.dark.container_hex, 'glyph': self.dark.glyph_hex})
        container = ET.fromstring(light)[0]
        self.assertIsNone(container.get('stroke'))
        self.assertIsNone(container.get('stroke-opacity'))

    def test_preserved_runtime_logo_gains_outline_then_loses_it_in_light(self):
        with tempfile.TemporaryDirectory() as tmp:
            theme = Path(tmp)
            build_theme(theme, self.dark, shape='pebble')
            icon = theme / 'scalable/apps/outline-test-app.svg'
            icon.write_text(apply_palette(self.icon(), self.light))
            build_theme(theme, self.dark, shape='pebble')
            self.assertEqual(ET.fromstring(icon.read_text())[0].get('stroke-opacity'), '0.10')
            build_theme(theme, self.light, shape='pebble')
            self.assertIsNone(ET.fromstring(icon.read_text())[0].get('stroke-opacity'))

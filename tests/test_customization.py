# SPDX-License-Identifier: GPL-3.0-only
"""Ranked wallpaper choices and independent persistent color channels."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from PIL import Image, ImageDraw

from pixel_monochrome import shapes
from pixel_monochrome.extractor import (
    DEFAULT_ACCENT_RGB, MaterialPalette, extract_dominant_color_from_image,
    extract_wallpaper_colors, get_current_palette, rgb_to_hsl,
)


class CustomizationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.patches = [patch.object(shapes, 'CONFIG_DIR', self.root),
                        patch.object(shapes, 'CONFIG_FILE', self.root / 'config.json')]
        for p in self.patches:
            p.start()
        self.wall = self.root / 'wall.png'
        im = Image.new('RGB', (192, 96), (40, 90, 200))
        draw = ImageDraw.Draw(im)
        draw.rectangle((128, 0, 175, 95), fill=(180, 50, 70))
        draw.rectangle((176, 0, 191, 95), fill=(30, 150, 60))
        im.save(self.wall)

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def test_ranked_colors_are_distinct_and_dominant_first(self):
        colors = extract_wallpaper_colors(str(self.wall))
        self.assertEqual(len(colors), 3)
        self.assertEqual(colors[0], extract_dominant_color_from_image(str(self.wall)))
        hues = [rgb_to_hsl(*c)[0] for c in colors]
        self.assertTrue(.50 < hues[0] < .75)
        self.assertTrue(hues[1] < .1 or hues[1] > .9)
        self.assertTrue(.25 < hues[2] < .45)
        self.assertEqual(colors, extract_wallpaper_colors(str(self.wall)))

    def test_grayscale_offers_one_neutral_choice(self):
        Image.new('RGB', (96, 96), (140, 140, 140)).save(self.wall)
        colors = extract_wallpaper_colors(str(self.wall))
        self.assertEqual(len(colors), 1)
        self.assertLess(rgb_to_hsl(*colors[0])[1], .01)

    def test_missing_wallpaper_offers_one_fallback(self):
        self.assertEqual(extract_wallpaper_colors(str(self.root / 'absent')), [DEFAULT_ACCENT_RGB])

    def test_nearby_hues_do_not_produce_duplicate_choices(self):
        im = Image.new('RGB', (192, 96), (200, 50, 50))
        ImageDraw.Draw(im).rectangle((96, 0, 191, 95), fill=(200, 85, 50))
        im.save(self.wall)
        self.assertEqual(len(extract_wallpaper_colors(str(self.wall))), 1)

    def test_preferences_preserve_shape_and_release_individual_channels(self):
        shapes.set_active_shape('pebble')
        shapes.set_color_preferences(1, 'dark', '#123', '#def')
        self.assertEqual(shapes.get_color_overrides(), ('#112233', '#ddeeff'))
        shapes.set_color_preferences(1, 'dark', None, '#def')
        self.assertEqual(shapes.get_color_overrides(), (None, '#ddeeff'))
        self.assertEqual(shapes.get_color_preferences()['wallpaper_color'], 1)
        self.assertEqual(shapes._load_config()['shape'], 'pebble')

    def test_invalid_preferences_do_not_modify_config(self):
        shapes.set_active_shape('pebble')
        before = shapes.CONFIG_FILE.read_text()
        for args in ((-1,), (5,), (True,), (0, 'bad'), (0, 'dark', 'not-a-color')):
            with self.assertRaises(ValueError):
                shapes.set_color_preferences(*args)
            self.assertEqual(shapes.CONFIG_FILE.read_text(), before)

    def test_selected_rank_is_used_and_missing_rank_falls_back(self):
        shapes.set_color_preferences(1)
        with patch('pixel_monochrome.extractor.get_gnome_wallpaper_path', return_value=str(self.wall)):
            choices = extract_wallpaper_colors(str(self.wall))
            self.assertEqual(get_current_palette(dark_mode=False).base_rgb, choices[1])
            shapes.set_color_preferences(4)
            self.assertEqual(get_current_palette(dark_mode=False).base_rgb, choices[0])

    def test_custom_background_does_not_replace_automatic_ink(self):
        base = MaterialPalette((30, 150, 60))
        self.assertEqual(base.with_overrides(background='#ff00ff').glyph_rgb, base.glyph_rgb)
        shapes.set_color_preferences(1, background='#ff00ff')
        with patch('pixel_monochrome.extractor.get_gnome_wallpaper_path', return_value=str(self.wall)):
            automatic = get_current_palette(dark_mode=False, use_overrides=False)
            custom = get_current_palette(dark_mode=False)
            self.assertEqual(custom.glyph_rgb, automatic.glyph_rgb)
            self.assertEqual(custom.container_hex, '#ff00ff')

    def test_custom_ink_survives_wallpaper_change(self):
        shapes.set_color_preferences(0, foreground='#112233')
        with patch('pixel_monochrome.extractor.get_gnome_wallpaper_path', return_value=str(self.wall)):
            before = get_current_palette(dark_mode=False)
            Image.new('RGB', (96, 96), (30, 150, 60)).save(self.wall)
            after = get_current_palette(dark_mode=False)
            self.assertEqual(before.glyph_hex, after.glyph_hex)
            self.assertNotEqual(before.container_hex, after.container_hex)

    def test_saved_scheme_and_environment_precedence(self):
        with patch.dict('os.environ', {'PIXEL_MONOCHROME_SCHEME': ''}):
            shapes.set_color_preferences(scheme='dark')
            self.assertTrue(get_current_palette(custom_hex='#aabbcc').dark_mode)
            shapes.set_color_preferences(scheme='system')
            with patch('pixel_monochrome.extractor.is_dark_color_scheme', return_value=True):
                self.assertTrue(get_current_palette(custom_hex='#aabbcc').dark_mode)
        with patch.dict('os.environ', {'PIXEL_MONOCHROME_SCHEME': 'light'}):
            self.assertFalse(get_current_palette(custom_hex='#aabbcc').dark_mode)


if __name__ == '__main__':
    unittest.main()

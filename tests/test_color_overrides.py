# SPDX-License-Identifier: GPL-3.0-only
"""
Tests for the manual foreground / background colour setter.

Covers hex validation, the on-disk override store, and the way
``get_current_palette`` layers pinned colours on top of the wallpaper palette.
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pixel_monochrome import shapes
from pixel_monochrome.extractor import (
    MaterialPalette,
    get_current_palette,
    normalize_hex_color,
)


class NormalizeHexTest(unittest.TestCase):
    def test_accepts_six_digit(self):
        self.assertEqual(normalize_hex_color("#A1B2C3"), "#a1b2c3")
        self.assertEqual(normalize_hex_color("A1B2C3"), "#a1b2c3")

    def test_expands_three_digit(self):
        self.assertEqual(normalize_hex_color("#abc"), "#aabbcc")

    def test_rejects_garbage(self):
        for bad in ("blue", "#12345", "#gggggg", "", None):
            with self.assertRaises(ValueError):
                normalize_hex_color(bad)


class OverrideStoreTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._orig_dir = shapes.CONFIG_DIR
        self._orig_file = shapes.CONFIG_FILE
        shapes.CONFIG_DIR = Path(self._tmp.name)
        shapes.CONFIG_FILE = Path(self._tmp.name) / "config.json"

    def tearDown(self):
        shapes.CONFIG_DIR = self._orig_dir
        shapes.CONFIG_FILE = self._orig_file
        self._tmp.cleanup()

    def test_round_trip_and_partial(self):
        self.assertEqual(shapes.get_color_overrides(), (None, None))

        shapes.set_color_overrides(foreground="#111111")
        self.assertEqual(shapes.get_color_overrides(), ("#111111", None))

        shapes.set_color_overrides(background="#eeeeee")
        self.assertEqual(shapes.get_color_overrides(), ("#111111", "#eeeeee"))

    def test_clear(self):
        shapes.set_color_overrides(foreground="#111111", background="#eeeeee")
        shapes.set_color_overrides(clear=True)
        self.assertEqual(shapes.get_color_overrides(), (None, None))

    def test_shape_setting_is_preserved(self):
        shapes.set_active_shape("pebble")
        shapes.set_color_overrides(foreground="#123456")
        self.assertEqual(shapes.get_active_shape("Pixel-Monochrome-Pebble"), "pebble")


class PaletteOverrideTest(unittest.TestCase):
    def test_with_overrides_pins_both_colours(self):
        base = MaterialPalette((82, 130, 160))
        pinned = base.with_overrides(foreground="#1b1b1b", background="#ffd54f")
        self.assertEqual(pinned.glyph_hex, "#1b1b1b")
        self.assertEqual(pinned.container_hex, "#ffd54f")

    def test_with_overrides_rejects_bad_hex(self):
        base = MaterialPalette((82, 130, 160))
        with self.assertRaises(ValueError):
            base.with_overrides(foreground="not-a-colour")

    def test_get_current_palette_honours_pinned_colours(self):
        with tempfile.TemporaryDirectory() as tmp:
            orig_dir, orig_file = shapes.CONFIG_DIR, shapes.CONFIG_FILE
            shapes.CONFIG_DIR = Path(tmp)
            shapes.CONFIG_FILE = Path(tmp) / "config.json"
            try:
                shapes.set_color_overrides(foreground="#101010", background="#f0f0f0")
                palette = get_current_palette()
                self.assertEqual(palette.glyph_hex, "#101010")
                self.assertEqual(palette.container_hex, "#f0f0f0")

                # Opting out returns the wallpaper-derived palette.
                auto = get_current_palette(use_overrides=False)
                self.assertNotEqual(auto.container_hex, "#f0f0f0")
            finally:
                shapes.CONFIG_DIR, shapes.CONFIG_FILE = orig_dir, orig_file


class OutlineNormalisationTest(unittest.TestCase):
    """The minimal line-art pass should never leave raw filled silhouettes."""

    def test_curated_flat_silhouettes_stay_filled(self):
        from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS, KEEP_FILLED

        self.assertTrue(KEEP_FILLED)  # sanity: the allow-list is populated
        for name in KEEP_FILLED:
            self.assertIn('fill="__GLYPH_COLOR__"', APP_GLYPHS[name], name)

    def test_other_glyphs_are_stroked(self):
        from pixel_monochrome.glyphs.apps_glyphs import (
            APP_GLYPHS,
            KEEP_AS_IS,
            KEEP_FILLED,
        )

        exempt = KEEP_FILLED | KEEP_AS_IS
        for name, glyph in APP_GLYPHS.items():
            if name in exempt:
                continue
            if 'fill="__GLYPH_COLOR__"' in glyph:
                self.fail(f"{name} still contains a raw filled silhouette")


if __name__ == "__main__":
    unittest.main()

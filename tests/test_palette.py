# SPDX-License-Identifier: GPL-3.0-only
"""
Tests for palette generation: light/dark variants and contrast invariants.

The palette uses fixed tonal lightness for containers and glyphs, so
glyph/container contrast must stay readable for any wallpaper hue or
saturation, in both color schemes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import colorsys
import unittest

from pixel_monochrome.extractor import (
    MaterialPalette,
    get_current_palette,
    rgb_to_hsl,
)

MIN_CONTRAST = 4.5  # WCAG AA for text; icon glyphs are graphical objects


def _srgb_linear(channel: float) -> float:
    channel /= 255.0
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb):
    r, g, b = (_srgb_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a, b) -> float:
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _base_colors():
    for hue in range(0, 360, 15):
        for sat in (0.0, 0.15, 0.35, 0.6, 0.85, 1.0):
            r, g, b = colorsys.hls_to_rgb(hue / 360.0, 0.5, sat)
            yield (int(r * 255), int(g * 255), int(b * 255))


class ContrastInvariantsTest(unittest.TestCase):
    def _assert_readable(self, dark_mode):
        worst = {"app": 99.0, "folder": 99.0, "mime": 99.0, "device": 99.0}
        for base in _base_colors():
            p = MaterialPalette(base, dark_mode=dark_mode)
            worst["app"] = min(worst["app"], contrast_ratio(p.container_rgb, p.glyph_rgb))
            worst["folder"] = min(
                worst["folder"], contrast_ratio(p.folder_body_rgb, p.folder_glyph_rgb)
            )
            worst["mime"] = min(
                worst["mime"], contrast_ratio(p.mime_body_rgb, p.mime_glyph_rgb)
            )
            worst["device"] = min(
                worst["device"], contrast_ratio(p.device_body_rgb, p.device_glyph_rgb)
            )
        for name, ratio in worst.items():
            self.assertGreaterEqual(
                ratio, MIN_CONTRAST, f"{name} contrast too low in dark_mode={dark_mode}"
            )

    def test_light_mode_contrast(self):
        self._assert_readable(False)

    def test_dark_mode_contrast(self):
        self._assert_readable(True)

    def test_dark_folders_stand_out_on_file_manager_surface(self):
        for base in _base_colors():
            palette = MaterialPalette(base, dark_mode=True)
            self.assertGreaterEqual(
                contrast_ratio(palette.folder_body_rgb, (30, 30, 30)), 3.0,
                f"Folder silhouette disappears into the dark file view: {base}",
            )


class PaletteBehaviourTest(unittest.TestCase):
    def test_achromatic_base_yields_neutral_containers(self):
        p = MaterialPalette((130, 130, 130))
        _, container_s, _ = rgb_to_hsl(*p.container_rgb)
        _, glyph_s, _ = rgb_to_hsl(*p.glyph_rgb)
        self.assertLess(container_s, 0.01, "gray wallpaper must not produce a pink container")
        self.assertLess(glyph_s, 0.01, "gray wallpaper must also produce neutral ink")

    def test_ink_and_container_share_wallpaper_hue(self):
        for base in ((150, 50, 90), (40, 140, 80), (60, 80, 180)):
            expected_h, _, _ = rgb_to_hsl(*base)
            for dark_mode in (False, True):
                p = MaterialPalette(base, dark_mode=dark_mode)
                colors = (p.glyph_rgb, p.folder_glyph_rgb, p.mime_glyph_rgb, p.device_glyph_rgb)
                colors += (p.container_rgb,)
                for color in colors:
                    hue, _, _ = rgb_to_hsl(*color)
                    distance = abs(hue - expected_h)
                    self.assertLess(min(distance, 1.0 - distance), 0.02)

    def test_dark_background_has_only_a_faint_tint(self):
        for base in _base_colors():
            p = MaterialPalette(base, dark_mode=True)
            _, saturation, lightness = rgb_to_hsl(*p.container_rgb)
            self.assertLessEqual(lightness, 0.15, "Dark tiles must stay near charcoal")
            self.assertLessEqual(saturation, 0.12, "Wallpaper tint must stay subtle")
            self.assertLessEqual(max(p.container_rgb) - min(p.container_rgb), 8)
            self.assertEqual(p.device_body_rgb, p.container_rgb)

    def test_dark_background_changes_with_wallpaper_but_not_brightness(self):
        colors = [MaterialPalette(base, dark_mode=True).container_hex
                  for base in ((200, 0, 0), (0, 200, 0), (0, 0, 200))]
        self.assertEqual(len(set(colors)), 3)
        for base in ((0, 0, 0), (128, 128, 128), (255, 255, 255)):
            p = MaterialPalette(base, dark_mode=True)
            self.assertEqual(len(set(p.container_rgb)), 1, "Neutral wallpaper must stay neutral")
            self.assertLessEqual(max(p.container_rgb), 38)

    def test_dark_container_is_darker_than_light(self):
        light = MaterialPalette((33, 73, 156), dark_mode=False)
        dark = MaterialPalette((33, 73, 156), dark_mode=True)
        self.assertLess(
            relative_luminance(dark.container_rgb), relative_luminance(light.container_rgb)
        )
        self.assertGreater(
            relative_luminance(dark.glyph_rgb), relative_luminance(light.glyph_rgb)
        )

    def test_chroma_is_bounded(self):
        for base in _base_colors():
            for dark_mode in (False, True):
                p = MaterialPalette(base, dark_mode=dark_mode)
                _, s, _ = rgb_to_hsl(*p.container_rgb)
                self.assertLessEqual(s, 0.53)

    def test_identical_input_is_deterministic(self):
        a = MaterialPalette((12, 200, 90)).to_dict()
        b = MaterialPalette((12, 200, 90)).to_dict()
        self.assertEqual(a, b)

    def test_to_dict_exposes_all_tokens(self):
        d = MaterialPalette((10, 20, 30)).to_dict()
        self.assertEqual(
            set(d),
            {
                "BASE_COLOR",
                "CONTAINER_COLOR",
                "GLYPH_COLOR",
                "FOLDER_BODY",
                "FOLDER_TAB",
                "FOLDER_GLYPH",
                "MIME_BODY",
                "MIME_FOLD",
                "MIME_GLYPH",
                "DEVICE_BODY",
                "DEVICE_GLYPH",
            },
        )

    def test_custom_hex_honours_dark_mode_flag(self):
        light = get_current_palette(custom_hex="#1A73E8", dark_mode=False)
        dark = get_current_palette(custom_hex="#1A73E8", dark_mode=True)
        self.assertFalse(light.dark_mode)
        self.assertTrue(dark.dark_mode)
        self.assertNotEqual(light.container_hex, dark.container_hex)


if __name__ == "__main__":
    unittest.main()

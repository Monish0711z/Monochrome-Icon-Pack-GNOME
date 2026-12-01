# SPDX-License-Identifier: GPL-3.0-only
"""
Tests for wallpaper color extraction.

Coverage mirrors the edge cases the extractor must survive:
grayscale wallpapers, saturated acccents, gradients/multicolor wallpapers,
determinism, and bounded output.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest

from PIL import Image, ImageDraw

from pixel_monochrome.extractor import (
    DEFAULT_ACCENT_RGB,
    extract_dominant_color_from_image,
    rgb_to_hsl,
)


class ExtractionTest(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path

        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _save(self, name, image):
        path = self.tmp / name
        image.convert("RGB").save(path)
        return path

    def _grayscale(self):
        im = Image.new("RGB", (200, 200))
        for y in range(200):
            v = int(30 + y * 190 / 200)
            for x in range(200):
                im.putpixel((x, y), (v, v, v))
        return im

    def test_missing_file_returns_documented_fallback(self):
        result = extract_dominant_color_from_image(str(self.tmp / "nope.png"))
        self.assertEqual(result, DEFAULT_ACCENT_RGB)

    def test_grayscale_is_neutral_and_mid_lightness(self):
        path = self._save("gray.png", self._grayscale())
        r, g, b = extract_dominant_color_from_image(str(path))
        h, s, l = rgb_to_hsl(r, g, b)
        self.assertLess(s, 0.02, "grayscale wallpaper must not invent a hue")
        self.assertGreaterEqual(l, 0.35)
        self.assertLessEqual(l, 0.75)

    def test_pure_black_and_white_are_neutral(self):
        for name, fill in (("black.png", (0, 0, 0)), ("white.png", (255, 255, 255))):
            path = self._save(name, Image.new("RGB", (64, 64), fill))
            _, s, _ = rgb_to_hsl(*extract_dominant_color_from_image(str(path)))
            self.assertLess(s, 0.02, f"{name} should fall back to a neutral tone")

    def test_tiny_saturated_accent_is_not_selected(self):
        # 99.7% near-neutral grey-blue + a 1% vivid red square.
        im = Image.new("RGB", (200, 200), (120, 125, 130))
        ImageDraw.Draw(im).rectangle([98, 98, 102, 102], fill=(255, 0, 0))
        path = self._save("tiny.png", im)
        _, s, _ = rgb_to_hsl(*extract_dominant_color_from_image(str(path)))
        self.assertLess(s, 0.10, "a tiny vivid accent must not hijack the theme")

    def test_dominant_region_wins_over_outlier(self):
        # 80% blue, 20% vivid red -- the large blue area should dominate.
        im = Image.new("RGB", (100, 100), (40, 90, 200))
        ImageDraw.Draw(im).rectangle([0, 80, 99, 99], fill=(255, 0, 0))
        path = self._save("blue.png", im)
        h, s, _ = rgb_to_hsl(*extract_dominant_color_from_image(str(path)))
        self.assertTrue(0.50 < h < 0.75, f"expected blue hue, got {h * 360:.0f}")

    def test_gradient_is_deterministic(self):
        import math

        im = Image.new("RGB", (360, 60))
        for x in range(360):
            r = int(127 + 127 * math.sin(x / 360 * 6.283))
            g = int(127 + 127 * math.sin(x / 360 * 6.283 + 2.09))
            b = int(127 + 127 * math.sin(x / 360 * 6.283 + 4.19))
            for y in range(60):
                im.putpixel((x, y), (max(0, r), max(0, g), max(0, b)))
        path = self._save("grad.png", im)
        first = extract_dominant_color_from_image(str(path))
        self.assertEqual(first, extract_dominant_color_from_image(str(path)))

    def test_output_is_bounded(self):
        """Chromatic results stay within the documented saturation/lightness range."""
        im = Image.new("RGB", (100, 100), (255, 0, 0))
        path = self._save("red.png", im)
        _, s, l = rgb_to_hsl(*extract_dominant_color_from_image(str(path)))
        self.assertGreaterEqual(s, 0.249)
        self.assertLessEqual(s, 0.851)
        self.assertGreaterEqual(l, 0.349)
        self.assertLessEqual(l, 0.721)


if __name__ == "__main__":
    unittest.main()

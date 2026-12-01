# SPDX-License-Identifier: GPL-3.0-only
"""
Tests for curated-glyph resolution in the auto-themer.

The resolver must cope with plain names, reverse-DNS desktop IDs (flatpaks) and
absolute icon paths (``Icon=/opt/app/.icons/spotify.png``), while never
inventing a glyph for something unknown.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pixel_monochrome.auto_themer import resolve_canonical_glyph
from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS


class ResolveCanonicalGlyphTest(unittest.TestCase):
    def test_plain_name(self):
        self.assertEqual(resolve_canonical_glyph("terminal"), "terminal")
        self.assertEqual(resolve_canonical_glyph("gufw"), "firewall")

    def test_reverse_dns(self):
        self.assertEqual(resolve_canonical_glyph("org.gnome.TextEditor"), "text-editor")
        self.assertEqual(resolve_canonical_glyph("org.gnome.Nautilus"), "nautilus")

    def test_absolute_path_without_extension(self):
        # Extensionless absolute icon identifiers must still resolve safely.
        self.assertEqual(
            resolve_canonical_glyph("/home/example/AppImages/.icons/nautilus"),
            "nautilus",
        )

    def test_absolute_path_with_extension(self):
        self.assertEqual(resolve_canonical_glyph("/opt/terminal/terminal.png"), "terminal")
        self.assertEqual(
            resolve_canonical_glyph(
                "/usr/share/icons/hicolor/256x256/apps/terminal.png"
            ),
            "terminal",
        )

    def test_unknown_stays_unknown(self):
        self.assertIsNone(resolve_canonical_glyph("/some/path/to/unknown-thing.svg"))
        self.assertIsNone(resolve_canonical_glyph("totally-made-up-app"))
        self.assertIsNone(resolve_canonical_glyph(""))

    def test_resolved_names_exist(self):
        for ident in ("nautilus", "/opt/x/y/terminal.png", "org.gnome.TextEditor"):
            canonical = resolve_canonical_glyph(ident)
            self.assertIn(canonical, APP_GLYPHS)


if __name__ == "__main__":
    unittest.main()

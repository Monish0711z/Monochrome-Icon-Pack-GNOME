# SPDX-License-Identifier: GPL-3.0-only
"""
Icon-set integrity and build smoke tests.

Guards against the concrete defects found during review:
* alias entries that point at a non-existent glyph,
* unreachable glyphs (e.g. the previously unreachable "mail" glyph),
* duplicated dictionary keys (a later key silently shadowing an earlier one),
* a build that emits dangling symlinks or a missing index.theme.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ast
import importlib
import inspect
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import Counter

from pixel_monochrome.auto_themer import resolve_canonical_glyph
from pixel_monochrome.glyphs.apps_glyphs import APP_ALIASES, APP_GLYPHS
from pixel_monochrome.extractor import MaterialPalette
from pixel_monochrome.theme_builder import build_theme

# (module, glyph-dict name, alias-dict name) for every context.
CONTEXTS = [
    ("apps", "apps_glyphs", "APP_GLYPHS", "APP_ALIASES"),
    ("devices", "devices_glyphs", "DEVICE_GLYPHS", "DEVICE_ALIASES"),
    ("mimetypes", "mimetypes_glyphs", "MIME_EMBLEMS", "MIME_ALIASES"),
    ("actions", "actions_glyphs", "ACTION_GLYPHS_512", "ACTION_ALIASES"),
    ("status", "status_glyphs", "STATUS_GLYPHS_512", "STATUS_ALIASES"),
    ("categories", "categories_glyphs", "CATEGORY_GLYPHS_512", "CATEGORY_ALIASES"),
]


def _duplicate_keys_in_source(module):
    """Return {var_name: {key: count}} for duplicated dict literal keys."""
    tree = ast.parse(inspect.getsource(module))
    duplicates = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            value, targets = node.value, node.targets
        elif isinstance(node, ast.AnnAssign):
            value, targets = node.value, [node.target]
        else:
            continue
        for target in targets:
            if not isinstance(target, ast.Name) or not isinstance(value, ast.Dict):
                continue
            keys = [k.value for k in value.keys if isinstance(k, ast.Constant)]
            dups = {k: c for k, c in Counter(keys).items() if c > 1}
            if dups:
                duplicates.setdefault(target.id, {}).update(dups)
    return duplicates


class GlyphIntegrityTest(unittest.TestCase):
    def test_every_context_alias_points_to_a_real_glyph(self):
        for context, module_name, glyph_var, alias_var in CONTEXTS:
            module = importlib.import_module(f"pixel_monochrome.glyphs.{module_name}")
            glyphs = getattr(module, glyph_var)
            aliases = getattr(module, alias_var)
            missing = {a: c for a, c in aliases.items() if c not in glyphs}
            self.assertEqual(
                missing, {}, f"{context} aliases point at missing glyphs: {missing}"
            )

    def test_no_duplicate_dict_keys_anywhere(self):
        for _context, module_name, _g, _a in CONTEXTS:
            module = importlib.import_module(f"pixel_monochrome.glyphs.{module_name}")
            duplicates = _duplicate_keys_in_source(module)
            self.assertEqual(
                duplicates,
                {},
                f"{module_name} has shadowed dict keys: {duplicates}",
            )

    def test_mail_glyph_is_reachable(self):
        for identifier in ("org.gnome.Evolution", "evolution", "thunderbird", "mail"):
            self.assertEqual(resolve_canonical_glyph(identifier), "mail")

    def test_common_gnome_apps_resolve(self):
        expected = {
            "org.gnome.Nautilus": "nautilus",
            "org.gnome.Settings": "settings",
            "org.gnome.TextEditor": "text-editor",
            "org.gnome.Software": "software",
            "gufw": "firewall",
            "firewall-config": "firewall",
        }
        for identifier, canonical in expected.items():
            self.assertEqual(resolve_canonical_glyph(identifier), canonical)


class BuildSmokeTest(unittest.TestCase):
    def test_hard_disk_uses_custom_colors_without_changing_other_devices(self):
        for foreground, background in (("#123456", "#fedcba"), (None, "#fedcba"), ("#123456", None)):
            with self.subTest(foreground=foreground, background=background), tempfile.TemporaryDirectory() as tmp:
                palette = MaterialPalette((70, 100, 160)).with_overrides(
                    foreground=foreground, background=background)
                theme = build_theme(Path(tmp), palette=palette, shape="pebble")
                devices = theme / "scalable/devices"
                disk = ET.parse(devices / "drive-harddisk.svg").getroot()
                self.assertEqual(disk[0].get("fill"), palette.container_hex)
                self.assertEqual(disk[1].get("fill"), palette.glyph_hex)
                self.assertEqual(disk[1].get("stroke"), palette.glyph_hex)
                laptop = ET.parse(devices / "laptop.svg").getroot()
                self.assertEqual(laptop[0].get("fill"), palette.device_body_hex)
                self.assertEqual(laptop[1].get("fill"), palette.device_glyph_hex)
                for alias in ("drive-harddisk-system", "drive-harddisk-usb", "drive-harddisk-solidstate"):
                    self.assertEqual((devices / f"{alias}.svg").resolve(), devices / "drive-harddisk.svg")

    def test_build_produces_a_valid_theme_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            theme_dir = Path(tmp) / "Pixel-Monochrome"
            build_theme(theme_dir, palette=MaterialPalette((33, 73, 156)), shape="circle")

            self.assertTrue((theme_dir / "index.theme").exists())
            index = (theme_dir / "index.theme").read_text(encoding="utf-8")
            self.assertIn("Directories=", index)

            for context in ("apps", "places", "devices", "mimetypes"):
                self.assertTrue(
                    (theme_dir / "scalable" / context).is_dir(),
                    f"missing scalable/{context}",
                )

            apps = theme_dir / "scalable" / "apps"
            self.assertTrue((apps / "mail.svg").exists())
            for entry in apps.iterdir():
                if entry.is_symlink():
                    self.assertTrue(
                        entry.resolve().exists(), f"dangling symlink: {entry.name}"
                    )


if __name__ == "__main__":
    unittest.main()

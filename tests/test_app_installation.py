# SPDX-License-Identifier: GPL-3.0-only
"""Regression checks for install events, original logo extraction and launchers."""
import tempfile
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from PIL import Image
from gi.repository import Gio
from pixel_monochrome import auto_themer as a
from pixel_monochrome import watcher as w
from pixel_monochrome.extractor import MaterialPalette

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="20" fill="#3465a4"/><path fill="#fff" d="M24 24h16v16H24z"/></svg>'


class InstallationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.local = self.home / '.local/share/applications'
        self.local.mkdir(parents=True)
        self.source = self.home / 'original-logo.svg'
        self.source.write_text(SVG)
        self.theme = self.home / '.local/share/icons/Pixel-Monochrome'
        self.apps = self.theme / 'scalable/apps'
        self.apps.mkdir(parents=True)
        self.palette = MaterialPalette((60, 100, 140))
        self.home_patch = patch('pathlib.Path.home', return_value=self.home)
        self.home_patch.start()
        self.icons_patch = patch.object(a, 'ICON_SEARCH_DIRS', [self.home / '.local/share/icons/hicolor'])
        self.icons_patch.start()

    def tearDown(self):
        self.home_patch.stop()
        self.icons_patch.stop()
        self.tmp.cleanup()

    def desktop(self, name='example.desktop', icon=None, parent=None):
        p = (parent or self.local) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('[Desktop Entry]\nName=Example\nType=Application\n'
                     'Exec="/opt/Example App/run" %U\n'
                     f'Icon={icon or self.source}\nActions=Open;\n\n'
                     '[Desktop Action Open]\nName=Open\nExec=/opt/Example/action %u\nIcon=action-logo\n')
        return p

    def test_svg_conversion_does_not_require_cairosvg(self):
        with patch.dict('sys.modules', {'cairosvg': None}):
            result = a.generate_monochrome_svg_for_app(str(self.source), self.palette, shape='pebble', allow_fallback=False)
        self.assertIn('Auto-extracted & color-transformed vector logo', result)
        self.assertNotIn('Generic App:', result)

    def test_extensionless_svg_uses_vector_extraction(self):
        extensionless = self.home / 'appimage-logo'
        extensionless.write_text(SVG)
        result = a.generate_monochrome_svg_for_app(str(extensionless), self.palette, shape='pebble', allow_fallback=False)
        self.assertIn('vector logo', result)

    def test_absolute_icon_rewrites_only_main_icon_and_preserves_source(self):
        desktop = self.desktop()
        commands = [l for l in desktop.read_text().splitlines() if l.startswith('Exec=')]
        self.assertTrue(a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='pebble'))
        text = desktop.read_text()
        self.assertIn('Icon=example\n', text)
        self.assertIn(f'{a.ORIGINAL_ICON_KEY}={self.source}', text)
        self.assertEqual(a.desktop_icon_identifier(desktop), str(self.source))
        self.assertEqual(commands, [l for l in text.splitlines() if l.startswith('Exec=')])
        self.assertIn('Icon=action-logo', text)
        self.assertFalse(self.source.with_suffix('.svg.svg').exists())
        self.assertTrue(a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='pebble'))
        self.assertEqual(text, desktop.read_text())

    def test_vendor_launcher_remains_unchanged_user_override_is_created(self):
        desktop = self.desktop(parent=self.home / 'vendor/applications')
        before = desktop.read_bytes()
        a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='circle')
        self.assertEqual(desktop.read_bytes(), before)
        self.assertIn('Icon=example\n', (self.local / desktop.name).read_text())

    def test_original_fallback_survives_disappearing_appimage_mount(self):
        desktop = self.desktop()
        self.assertTrue(a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='pebble'))
        fallback = self.home / '.local/share/icons/hicolor/scalable/apps/example.svg'
        self.assertEqual(fallback.read_text(), SVG)
        self.source.unlink()
        self.assertTrue(a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='circle'))
        self.assertIn('vector logo', (self.apps / 'example.svg').read_text())

    def test_broken_appimage_svg_alias_finds_real_extensionless_logo(self):
        real = self.home / 'appimage-logo'
        real.write_text(SVG)
        broken = self.home / 'appimage-logo.svg'
        broken.symlink_to(broken.name)
        self.assertEqual(a.find_source_icon(str(broken)), real)

    def test_missing_icon_does_not_create_a_permanent_placeholder(self):
        desktop = self.desktop(icon=str(self.home / 'not-yet-installed.svg'))
        before = desktop.read_bytes()
        self.assertFalse(a.auto_theme_desktop_file(desktop, self.theme, self.palette))
        self.assertFalse((self.apps / 'example.svg').exists())
        self.assertEqual(desktop.read_bytes(), before)

    def test_scan_repairs_old_generic_icon_and_returns_changed_entries(self):
        desktop = self.desktop()
        (self.apps / 'example.svg').write_text('<!-- Generic App: old failed conversion -->')
        changed = []
        with patch.object(a, 'DESKTOP_DIRS', [self.local]), patch.object(a, 'update_icon_cache'):
            count = a.auto_theme_system(self.theme, self.palette, shape='pebble', changed_desktops=changed)
        self.assertEqual(count, 1)
        self.assertEqual(changed, [desktop])
        self.assertNotIn('Generic App:', (self.apps / 'example.svg').read_text())
        self.assertFalse(a.needs_auto_theme(desktop, self.theme))

    def test_icon_arriving_after_launcher_becomes_eligible(self):
        source = self.home / 'later.svg'
        desktop = self.desktop(icon=str(source))
        self.assertFalse(a.needs_auto_theme(desktop, self.theme))
        source.write_text(SVG)
        self.assertTrue(a.needs_auto_theme(desktop, self.theme))

    def test_named_icons_keep_desktop_file_unmodified(self):
        desktop = self.desktop(icon='test-named-icon')
        before = desktop.read_bytes()
        with patch.object(a, 'find_source_icon', return_value=self.source):
            self.assertTrue(a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='circle'))
        self.assertEqual(before, desktop.read_bytes())
        self.assertEqual((self.apps / 'test-named-icon.svg').readlink(), Path('example.svg'))

    def test_quoted_executable_name_does_not_invalidate_icon_cache(self):
        desktop = self.desktop()
        desktop.write_text(desktop.read_text().replace('/opt/Example App/run', '/opt/App/Launcher With Spaces'))
        self.assertTrue(a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='pebble'))
        self.assertFalse((self.apps / 'Launcher With Spaces.svg').exists())
        result = subprocess.run(['gtk-update-icon-cache', '-f', '-t', str(self.theme)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_common_launch_helpers_do_not_get_app_logo_aliases(self):
        desktop = self.desktop()
        desktop.write_text(desktop.read_text().replace('Exec="/opt/Example App/run" %U', 'Exec=flatpak run org.example.App'))
        self.assertTrue(a.auto_theme_desktop_file(desktop, self.theme, self.palette, shape='pebble'))
        self.assertFalse((self.apps / 'flatpak.svg').exists())

    def watcher(self):
        watcher = w.UnifiedThemeWatcher.__new__(w.UnifiedThemeWatcher)
        watcher.theme_dir = self.theme
        watcher.file_monitors = []
        watcher.directory_watches = {}
        watcher.pending_desktop_files = set()
        watcher.app_debounce_timer = None
        watcher.interface_settings = MagicMock()
        watcher.interface_settings.get_string.return_value = 'Pixel-Monochrome'
        watcher.is_theme_active = lambda: True
        watcher.is_theme_installed = lambda: True
        return watcher

    def test_atomic_rename_queues_destination_desktop(self):
        desktop = self.desktop()
        watcher = self.watcher()
        with patch.object(w.GLib, 'timeout_add', return_value=7):
            watcher.on_app_directory_changed(None, Gio.File.new_for_path(str(self.home / 'temp-file')),
                                            Gio.File.new_for_path(str(desktop)), Gio.FileMonitorEvent.RENAMED)
        self.assertIn(str(desktop), watcher.pending_desktop_files)

    def test_reconciliation_finds_export_directory_created_after_startup(self):
        directory = self.home / 'new-flatpak-export'
        watcher = self.watcher()
        with patch.object(w, 'DESKTOP_DIRS', [directory]), patch.object(w.GLib, 'timeout_add', return_value=7):
            watcher.setup_directory_monitors()
            self.assertEqual(watcher.directory_watches, {})
            desktop = self.desktop(parent=directory)
            self.assertTrue(watcher.reconcile_applications())
            self.assertIn(directory, watcher.directory_watches)
            self.assertIn(str(desktop), watcher.pending_desktop_files)
            for monitor in watcher.file_monitors:
                monitor.cancel()

    def test_nested_action_icon_is_not_used_as_main_icon(self):
        desktop = self.desktop()
        self.assertEqual(a.desktop_icon_identifier(desktop), str(self.source))


if __name__ == '__main__':
    unittest.main()

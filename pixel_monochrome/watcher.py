# SPDX-License-Identifier: GPL-3.0-only
"""
Pixel Monochrome Unified Watcher Daemon.
Monitors:
  1. GNOME wallpaper & dark mode changes via GSettings signals.
  2. Application installations & downloads across Flatpak, system, and user paths via Gio FileMonitors.
Instantly recolors and auto-themes with 0% idle CPU usage using kernel inotify.
"""

import importlib
import sys
import time
from pathlib import Path
from gi.repository import GLib, Gio
from pixel_monochrome import extractor as palette_engine
from pixel_monochrome.extractor import get_gnome_wallpaper_path
from pixel_monochrome.theme_builder import (
    recolor_theme,
    notify_gnome_shell,
    update_icon_cache,
    DEFAULT_THEME_DIR,
)
from pixel_monochrome.auto_themer import (
    auto_theme_desktop_file,
    auto_theme_desktop_file_everywhere,
    auto_theme_system,
    sync_variants_from,
    DESKTOP_DIRS,
    needs_auto_theme,
    installed_variant_dirs,
)
from pixel_monochrome.shapes import get_active_shape
from pixel_monochrome.shell import (
    is_shell_theme_active,
    recolor_shell_theme,
    notify_shell_theme,
)


# Source modules that this long-lived daemon imports once at start-up. They are
# reloaded before every rebuild so that edits made to the artwork/templates on
# disk take effect immediately instead of being silently ignored until restart.
_SOURCE_MODULES = (
    "pixel_monochrome.glyphs.apps_glyphs",
    "pixel_monochrome.glyphs.places_glyphs",
    "pixel_monochrome.glyphs.devices_glyphs",
    "pixel_monochrome.glyphs.mimetypes_glyphs",
    "pixel_monochrome.glyphs.actions_glyphs",
    "pixel_monochrome.glyphs.status_glyphs",
    "pixel_monochrome.glyphs.categories_glyphs",
    "pixel_monochrome.glyphs.emblems_emotes_glyphs",
    "pixel_monochrome.extractor",
    "pixel_monochrome.shapes",
    "pixel_monochrome.theme_builder",
    "pixel_monochrome.auto_themer",
    "pixel_monochrome.shell.shell_builder",
    "pixel_monochrome.shell",
)


class UnifiedThemeWatcher:
    def __init__(self, theme_dir: Path = DEFAULT_THEME_DIR):
        self.theme_dir = theme_dir
        self.last_wallpaper = None
        self.last_color_scheme = None
        self.recolor_debounce_timer = None
        self.app_debounce_timer = None
        self.pending_desktop_files: set[str] = set()

        self.bg_settings = Gio.Settings.new('org.gnome.desktop.background')
        self.interface_settings = Gio.Settings.new('org.gnome.desktop.interface')
        self.file_monitors = []
        self.directory_watches = {}
        self._last_theme_active = None
        self._last_shell_active = None

    def is_theme_active(self) -> bool:
        """Check if Pixel-Monochrome or any shape variant is currently set as the active icon theme in GNOME."""
        try:
            active = self.interface_settings.get_string('icon-theme')
            return active in {path.name for path in installed_variant_dirs()}
        except Exception:
            return False

    def is_shell_active(self) -> bool:
        """Check if Pixel-Monochrome is currently set as the active GNOME Shell theme."""
        from pixel_monochrome.release_install import read_state
        return bool(read_state().get("shell")) and is_shell_theme_active()

    def is_any_theme_active(self) -> bool:
        """Check if either the icon theme or the shell theme is active."""
        return self.is_theme_active() or self.is_shell_active()

    def is_theme_installed(self) -> bool:
        """Check if the theme directory exists."""
        return self.theme_dir.exists()

    def on_shell_theme_changed(self, settings, key):
        """Callback when the GNOME user shell theme changes."""
        is_active = self.is_shell_active()
        if is_active == self._last_shell_active:
            return

        self._last_shell_active = is_active
        if is_active:
            print("[Watcher] Pixel Monochrome shell theme activated! Syncing colors...")
            self.trigger_recolor()
        else:
            active_theme = self.user_theme_settings.get_string('name') if self.user_theme_settings else 'unknown'
            print(f"[Watcher] Active shell theme switched to '{active_theme}'.")

    def on_icon_theme_changed(self, settings, key):
        """Callback when the GNOME icon theme is changed."""
        active_theme = self.interface_settings.get_string('icon-theme')
        if active_theme == getattr(self, '_last_active_theme_name', None):
            return

        self._last_active_theme_name = active_theme
        is_active = bool(active_theme and active_theme.startswith('Pixel-Monochrome'))
        self._last_theme_active = is_active

        if is_active:
            print(f"[Watcher] Pixel Monochrome icon theme ('{active_theme}') is active.")
        else:
            print(f"[Watcher] Active icon theme switched to '{active_theme}'.")
            if not self.is_shell_active():
                if self.recolor_debounce_timer:
                    GLib.source_remove(self.recolor_debounce_timer)
                    self.recolor_debounce_timer = None
                if self.app_debounce_timer:
                    GLib.source_remove(self.app_debounce_timer)
                    self.app_debounce_timer = None
                self.pending_desktop_files.clear()

    def on_settings_changed(self, settings, key):
        """Callback when GSettings wallpaper or color-scheme changes."""
        if not self.is_any_theme_active():
            return

        curr_wallpaper = get_gnome_wallpaper_path()
        curr_scheme = self.interface_settings.get_string('color-scheme')

        if curr_wallpaper != self.last_wallpaper or curr_scheme != self.last_color_scheme:
            print(f"[Watcher] Wallpaper/Scheme change: key='{key}', wallpaper='{curr_wallpaper}', scheme='{curr_scheme}'")
            self.last_wallpaper = curr_wallpaper
            self.last_color_scheme = curr_scheme

            # Debounce rapid changes (0.4s)
            if self.recolor_debounce_timer:
                GLib.source_remove(self.recolor_debounce_timer)
            self.recolor_debounce_timer = GLib.timeout_add(400, self.trigger_recolor)

    def reload_sources(self):
        """Reload glyph/theme source modules from disk before a rebuild.

        This daemon imports the glyph tables once at start-up, so without this
        any wallpaper-triggered rebuild would keep regenerating the artwork that
        was on disk when the service started, silently reverting later edits.
        """
        for name in _SOURCE_MODULES:
            module = sys.modules.get(name)
            if module is None:
                continue
            try:
                importlib.reload(module)
            except Exception as exc:
                print(f"[Watcher] Could not reload {name}: {exc}", file=sys.stderr)

    def trigger_recolor(self):
        """Perform dynamic recolor of theme SVGs and shell theme."""
        self.recolor_debounce_timer = None
        if not self.is_any_theme_active():
            print("[Watcher] Skipping recolor: Neither Pixel Monochrome icon nor shell theme is active.")
            return False

        print("[Watcher] Triggering dynamic recolor from wallpaper...")
        self.reload_sources()
        try:
            palette = palette_engine.get_current_palette()
            if self.is_theme_active():
                active_theme_name = self.interface_settings.get_string('icon-theme')
                active_dir = Path.home() / ".local" / "share" / "icons" / active_theme_name
                if not active_dir.exists():
                    active_dir = self.theme_dir
                shape = get_active_shape(active_theme_name)
                recolor_theme(palette, active_dir, shape=shape)
                changed = []
                auto_theme_system(active_dir, palette=palette, force=False, shape=shape, changed_desktops=changed)
                for desktop in changed:
                    auto_theme_desktop_file_everywhere(desktop, palette, skip_existing=False)
                notify_gnome_shell(active_dir)
                print(f"[Watcher] Icons in {active_dir.name} updated ({shape}) with Container={palette.container_hex}, Glyph={palette.glyph_hex}")

                # Update all other shape variants so Tweaks is always in sync with active wallpaper
                icons_dir = Path.home() / ".local" / "share" / "icons"
                for d in installed_variant_dirs():
                    if d.is_dir() and d != active_dir and not d.name.endswith("-Alt"):
                        v_shape = get_active_shape(d.name)
                        recolor_theme(palette, d, shape=v_shape)

                # Backfill any app that only exists in the active variant so that
                # switching shape later never loses an icon.
                sync_variants_from(active_dir, palette)

            if self.is_shell_active():
                recolor_shell_theme(palette)
                notify_shell_theme()
                print(f"[Watcher] GNOME Shell theme recolored and refreshed synchronously.")
        except Exception as e:
            print(f"[Watcher] Error during recolor: {e}", file=sys.stderr)
        return False

    def on_app_directory_changed(self, monitor, file, other_file, event_type):
        """Callback when an application .desktop file is added, modified, or moved."""
        if not self.is_theme_active() or not self.is_theme_installed():
            return

        if event_type in (
            Gio.FileMonitorEvent.CREATED,
            Gio.FileMonitorEvent.CHANGED,
            Gio.FileMonitorEvent.CHANGES_DONE_HINT,
            Gio.FileMonitorEvent.ATTRIBUTE_CHANGED,
            Gio.FileMonitorEvent.MOVED_IN,
            Gio.FileMonitorEvent.RENAMED,
            Gio.FileMonitorEvent.MOVED,
        ):
            for changed in (file, other_file):
                path = changed.get_path() if changed else None
                if path and path.endswith('.desktop') and Path(path).is_file():
                    self.pending_desktop_files.add(path)
            if not self.pending_desktop_files:
                return

            if self.app_debounce_timer:
                GLib.source_remove(self.app_debounce_timer)
            self.app_debounce_timer = GLib.timeout_add(1000, self.trigger_auto_theme_pending)

    def trigger_auto_theme_pending(self):
        """Process queued newly installed applications."""
        self.app_debounce_timer = None
        if not self.pending_desktop_files:
            return False

        if not self.is_theme_active():
            print("[Watcher] Skipping auto-theming: Pixel Monochrome is not active.")
            self.pending_desktop_files.clear()
            return False

        print(f"[Watcher] Auto-theming {len(self.pending_desktop_files)} new/updated applications...")
        self.reload_sources()
        active_theme_name = self.interface_settings.get_string('icon-theme')
        active_dir = Path.home() / ".local" / "share" / "icons" / active_theme_name
        if not active_dir.exists():
            active_dir = self.theme_dir
        shape = get_active_shape(active_theme_name)
        palette = palette_engine.get_current_palette()
        themed_any = False

        for df in list(self.pending_desktop_files):
            try:
                ok = auto_theme_desktop_file(df, active_dir, palette, shape=shape)
                if ok:
                    themed_any = True
                    # Also theme the app in every other installed shape variant,
                    # each in its own shape, so switching shapes keeps the icon.
                    auto_theme_desktop_file_everywhere(df, palette, skip_existing=False)
                    print(f"[Watcher] Successfully themed application: {Path(df).name}")
            except Exception as e:
                print(f"[Watcher] Failed to auto-theme {df}: {e}", file=sys.stderr)

        self.pending_desktop_files.clear()

        if themed_any:
            update_icon_cache(active_dir)
            notify_gnome_shell(active_dir)
            print(f"[Watcher] GTK cache updated for {active_dir.name}.")

        return False

    def setup_directory_monitors(self):
        """Attach/repair monitors, including newly created Flatpak export dirs."""
        for ddir in DESKTOP_DIRS:
            previous = self.directory_watches.get(ddir)
            try:
                stat = ddir.stat()
                identity = (stat.st_dev, stat.st_ino)
            except OSError:
                identity = None
            if previous and previous[0] == identity:
                continue
            if previous:
                previous[1].cancel()
                self.file_monitors.remove(previous[1])
                del self.directory_watches[ddir]
            if ddir.exists():
                try:
                    gfile = Gio.File.new_for_path(str(ddir))
                    monitor = gfile.monitor_directory(Gio.FileMonitorFlags.WATCH_MOVES, None)
                    monitor.connect("changed", self.on_app_directory_changed)
                    self.file_monitors.append(monitor)
                    self.directory_watches[ddir] = (identity, monitor)
                    print(f"[Watcher] Monitoring desktop directory: {ddir}")
                except Exception as e:
                    print(f"[Watcher] Could not monitor {ddir}: {e}")

    def reconcile_applications(self):
        """Catch missed events and icons installed after their desktop entries.

        A cheap 30-second reconciliation also discovers export directories that
        did not exist at login or were atomically replaced by an installer.
        """
        self.setup_directory_monitors()
        if not self.is_theme_active() or not self.is_theme_installed():
            return True
        active_name = self.interface_settings.get_string('icon-theme')
        active_dir = Path.home() / '.local/share/icons' / active_name
        if not active_dir.is_dir():
            active_dir = self.theme_dir
        seen = set()
        for directory in DESKTOP_DIRS:
            if not directory.is_dir():
                continue
            for desktop in directory.glob('*.desktop'):
                if desktop.name in seen:
                    continue
                seen.add(desktop.name)
                if needs_auto_theme(desktop, active_dir):
                    self.pending_desktop_files.add(str(desktop))
        if self.pending_desktop_files and not self.app_debounce_timer:
            self.app_debounce_timer = GLib.timeout_add(1000, self.trigger_auto_theme_pending)
        return True

    def run(self):
        """Start the unified monitoring loop."""
        print("[Watcher] Starting Pixel Monochrome Unified Watcher...")
        self.last_wallpaper = get_gnome_wallpaper_path()
        self.last_color_scheme = self.interface_settings.get_string('color-scheme')
        self._last_theme_active = self.is_theme_active()
        self._last_shell_active = self.is_shell_active()

        # Connect GSettings signals
        self.bg_settings.connect('changed::picture-uri', self.on_settings_changed)
        self.bg_settings.connect('changed::picture-uri-dark', self.on_settings_changed)
        self.interface_settings.connect('changed::color-scheme', self.on_settings_changed)
        self.interface_settings.connect('changed::icon-theme', self.on_icon_theme_changed)

        # Connect user-theme shell theme signal if available
        try:
            self.user_theme_settings = Gio.Settings.new('org.gnome.shell.extensions.user-theme')
            self.user_theme_settings.connect('changed::name', self.on_shell_theme_changed)
        except Exception:
            self.user_theme_settings = None

        # Connect desktop directory inotify monitors
        self.setup_directory_monitors()
        GLib.timeout_add_seconds(30, self.reconcile_applications)

        # Catch up any unthemed applications on startup if active and installed
        if self.is_theme_active():
            try:
                active_theme_name = self.interface_settings.get_string('icon-theme')
                active_dir = Path.home() / ".local" / "share" / "icons" / active_theme_name
                if not active_dir.exists():
                    active_dir = self.theme_dir
                shape = get_active_shape(active_theme_name)
                palette = palette_engine.get_current_palette()
                changed = []
                auto_theme_system(active_dir, palette=palette, force=False, shape=shape, changed_desktops=changed)
                for desktop in changed:
                    auto_theme_desktop_file_everywhere(desktop, palette, skip_existing=False)
                if changed:
                    notify_gnome_shell(active_dir)
            except Exception as e:
                print(f"[Watcher] Startup scan notice: {e}")
        else:
            active_theme = self.interface_settings.get_string('icon-theme')
            print(f"[Watcher] Pixel Monochrome is currently idle (active icon-theme='{active_theme}').")

        loop = GLib.MainLoop()
        try:
            loop.run()
        except (KeyboardInterrupt, SystemExit):
            print("\n[Watcher] Stopped.")


def main():
    watcher = UnifiedThemeWatcher()
    watcher.run()


if __name__ == '__main__':
    main()

# SPDX-License-Identifier: GPL-3.0-only
"""Native GTK4/libadwaita icon color customizer; preview never mutates settings."""
from pathlib import Path
import subprocess
import sys
import threading

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, GdkPixbuf, Gio, GLib, Gtk

from pixel_monochrome.extractor import (
    DEFAULT_ACCENT_RGB, MaterialPalette, extract_wallpaper_colors,
    get_gnome_wallpaper_path, get_current_palette, is_dark_color_scheme, rgb_to_hex,
)
from pixel_monochrome.shapes import (
    get_active_shape, get_app_template, get_color_preferences, set_color_preferences,
)
from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS
from pixel_monochrome.theme_builder import apply_palette, update_icon_cache

ROOT = Path(__file__).resolve().parent.parent
APP_ICON = 'io.github.pixelmonochrome.Customize'


def contrast_ratio(a, b):
    def luminance(rgb):
        def linear(c):
            c /= 255
            return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
        return sum(w * linear(c) for w, c in zip((.2126, .7152, .0722), rgb))
    x, y = sorted((luminance(a), luminance(b)))
    return (y + .05) / (x + .05)


def make_texture(svg):
    loader = GdkPixbuf.PixbufLoader.new_with_type('svg')
    loader.set_size(96, 96)
    loader.write(svg.encode())
    loader.close()
    return Gdk.Texture.new_for_pixbuf(loader.get_pixbuf())


def rgba(hex_color):
    color = Gdk.RGBA()
    color.parse(hex_color)
    return color


def color_hex(color):
    return rgb_to_hex(*(round(c * 255) for c in (color.red, color.green, color.blue)))


class CustomizerWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title='Customize Icons',
                         default_width=660, default_height=860)
        self.set_icon_name(APP_ICON)
        self.prefs = get_color_preferences()
        self.shape = get_active_shape()
        self.wallpaper = get_gnome_wallpaper_path()
        self.choices = extract_wallpaper_colors(self.wallpaper) if self.wallpaper else [DEFAULT_ACCENT_RGB]
        self.selected = self.prefs['wallpaper_color']
        if self.selected >= len(self.choices):
            self.selected = 0
        self.scheme_names = ('light', 'dark', 'system')
        self.loading = True
        self.busy = False
        self.pictures, self.channels, self.choice_buttons = [], {}, []

        self.toasts = Adw.ToastOverlay()
        self.set_content(self.toasts)
        toolbar = Adw.ToolbarView()
        self.toasts.set_child(toolbar)
        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title='Customize Icons', subtitle='Pixel Monochrome'))
        toolbar.add_top_bar(header)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        toolbar.set_content(scroll)
        clamp = Adw.Clamp(maximum_size=600, tightening_threshold=540)
        scroll.set_child(clamp)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16,
                            margin_top=24, margin_bottom=28, margin_start=24, margin_end=24)
        clamp.set_child(self.body)
        title = Gtk.Label(label='Make it yours', xalign=0)
        title.add_css_class('title-1')
        self.body.append(title)
        subtitle = Gtk.Label(label='Choose colors from your wallpaper or set your own.', xalign=0, wrap=True)
        subtitle.add_css_class('dim-label')
        self.body.append(subtitle)

        preview = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8,
                          halign=Gtk.Align.CENTER, margin_top=4, margin_bottom=4)
        for name in ('nautilus', 'software', 'terminal', 'text-editor', 'customize-icons'):
            picture = Gtk.Picture(width_request=88, height_request=88,
                                  can_shrink=True, tooltip_text=name.title())
            self.pictures.append((name, picture))
            preview.append(picture)
        self.body.append(preview)
        self.contrast = Gtk.Label(xalign=0, wrap=True)
        self.contrast.add_css_class('caption')
        self.body.append(self.contrast)

        group = Adw.PreferencesGroup(title='Wallpaper colors',
                    description='Ranked by prominence and vibrancy. First is recommended.')
        swatches = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE,
                              max_children_per_line=5, min_children_per_line=len(self.choices),
                              row_spacing=8, column_spacing=8, homogeneous=True)
        first = None
        for i, seed in enumerate(self.choices):
            button = Gtk.ToggleButton(tooltip_text=f'Wallpaper color {i + 1}: {rgb_to_hex(*seed)}')
            if first is None:
                first = button
            else:
                button.set_group(first)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6,
                          margin_top=10, margin_bottom=10, margin_start=10, margin_end=10)
            sample = Gtk.Picture(width_request=56, height_request=56)
            box.append(sample)
            box.append(Gtk.Label(label=f'{i + 1}' + (' · Best' if i == 0 else '')))
            button.set_child(box)
            button.connect('toggled', self.choose, i)
            self.choice_buttons.append((button, sample, seed))
            swatches.append(button)
        group.add(swatches)
        self.body.append(group)
        self.choice_buttons[self.selected][0].set_active(True)
        self.wallpaper_note = Gtk.Label(xalign=0, wrap=True)
        self.wallpaper_note.add_css_class('caption')
        self.wallpaper_note.set_text(
            'This wallpaper has one distinct color.' if self.wallpaper and len(self.choices) == 1
            else 'No readable wallpaper found. Showing the default blue.' if not self.wallpaper
            else f'{len(self.choices)} distinct wallpaper colors available.')
        group.add(self.wallpaper_note)

        colors = Adw.PreferencesGroup(title='Icon colors',
                   description='Custom colors override the wallpaper until you turn automatic back on.')
        self.scheme = Adw.ComboRow(title='Appearance', model=Gtk.StringList.new(['Light', 'Dark', 'Follow system']))
        self.scheme.set_selected(self.scheme_names.index(self.prefs['scheme']))
        self.scheme.connect('notify::selected', self.refresh)
        colors.add(self.scheme)
        initial, _ = self.palette()
        for key, title, automatic in (
            ('foreground', 'Foreground', initial.glyph_hex),
            ('background', 'Background', initial.container_hex),
        ):
            row = Adw.ActionRow(title=title)
            switch = Gtk.Switch(active=self.prefs[key] is None, valign=Gtk.Align.CENTER,
                                tooltip_text='Use automatic theme color')
            dialog = Gtk.ColorDialog(title=f'Choose {title.lower()} color', with_alpha=False)
            picker = Gtk.ColorDialogButton(dialog=dialog, rgba=rgba(self.prefs[key] or automatic),
                                          valign=Gtk.Align.CENTER)
            row.add_suffix(Gtk.Label(label='Auto', css_classes=['dim-label']))
            row.add_suffix(switch)
            row.add_suffix(picker)
            self.channels[key] = (row, switch, picker)
            switch.connect('notify::active', self.refresh)
            picker.connect('notify::rgba', self.refresh)
            colors.add(row)
        self.body.append(colors)

        footer = Gtk.Box(spacing=12)
        reset = Gtk.Button(label='Restore defaults')
        reset.connect('clicked', self.reset)
        footer.append(reset)
        self.apply_button = Gtk.Button(label='Apply colors', hexpand=True)
        self.apply_button.add_css_class('suggested-action')
        self.apply_button.connect('clicked', self.apply)
        footer.append(self.apply_button)
        self.body.append(footer)
        self.status = Gtk.Label(label='Preview only · Apply to save your changes.', xalign=0, wrap=True)
        self.status.add_css_class('dim-label')
        self.body.append(self.status)
        self.loading = False
        self.refresh()
        self.bg_settings = Gio.Settings.new('org.gnome.desktop.background')
        self.bg_settings.connect('changed', self.wallpaper_changed)
        self.interface_settings = Gio.Settings.new('org.gnome.desktop.interface')
        self.interface_settings.connect('changed::color-scheme', self.refresh)

    def palette(self):
        scheme = self.scheme_names[self.scheme.get_selected()] if hasattr(self, 'scheme') else self.prefs['scheme']
        dark = is_dark_color_scheme() if scheme == 'system' else scheme == 'dark'
        base = MaterialPalette(self.choices[self.selected], dark_mode=dark)
        values = {}
        for key, (_, switch, picker) in self.channels.items():
            values[key] = None if switch.get_active() else color_hex(picker.get_rgba())
        return base.with_overrides(**values), values

    def choose(self, button, index):
        if button.get_active():
            self.selected = index
            self.refresh()

    def refresh(self, *_args):
        if self.loading:
            return
        palette, _ = self.palette()
        for key, (row, switch, picker) in self.channels.items():
            auto = switch.get_active()
            picker.set_sensitive(not auto)
            value = palette.glyph_hex if key == 'foreground' else palette.container_hex
            row.set_subtitle((('Theme default · ' if key == 'background' and palette.dark_mode else 'Wallpaper · ') if auto else 'Custom · ') + value)
            if auto and color_hex(picker.get_rgba()) != value:
                picker.set_rgba(rgba(value))
        for name, picture in self.pictures:
            picture.set_paintable(make_texture(apply_palette(get_app_template(self.shape).format(glyph=APP_GLYPHS[name]), palette)))
        for _, sample, seed in self.choice_buttons:
            p = MaterialPalette(seed, dark_mode=palette.dark_mode)
            sample.set_paintable(make_texture(apply_palette(get_app_template(self.shape).format(glyph=APP_GLYPHS['software']), p)))
        ratio = contrast_ratio(palette.container_rgb, palette.glyph_rgb)
        self.contrast.set_text(f'Foreground {palette.glyph_hex}   ·   Background {palette.container_hex}   ·   Contrast {ratio:.1f}:1'
                              + (' — Low contrast' if ratio < 3 else ''))
        self.status.set_text('Preview only · Apply to save your changes.')

    def reset(self, *_args):
        self.scheme.set_selected(self.scheme_names.index('system'))
        self.choice_buttons[0][0].set_active(True)
        for _, switch, _ in self.channels.values():
            switch.set_active(True)
        self.refresh()

    def wallpaper_changed(self, *_args):
        self.status.set_text('Wallpaper changed. Reopen Customize Icons to refresh its color choices.')
        self.apply_button.set_sensitive(False)

    def apply(self, *_args):
        if self.busy:
            return
        _, values = self.palette()
        if get_gnome_wallpaper_path() != self.wallpaper:
            self.wallpaper_changed()
            return
        self.busy = True
        self.body.set_sensitive(False)
        self.status.set_text('Applying colors…')
        scheme = self.scheme_names[self.scheme.get_selected()]
        def work():
            try:
                set_color_preferences(self.selected, scheme, **values)
                result = subprocess.run([sys.executable, str(ROOT / 'bin/pixel-monochrome'), '--recolor'],
                                        cwd=ROOT, capture_output=True, text=True, timeout=180)
                error = (result.stderr or result.stdout)[-1500:] if result.returncode else None
            except Exception as exc:
                error = str(exc)
            GLib.idle_add(self.applied, error)
        threading.Thread(target=work, daemon=True).start()

    def applied(self, error):
        self.busy = False
        self.body.set_sensitive(True)
        if error:
            self.status.set_text('Could not finish applying. ' + error)
        else:
            self.status.set_text('Colors applied. Your choices will survive wallpaper changes.')
            self.toasts.add_toast(Adw.Toast(title='Icon colors updated'))
        return False


def run_customizer():
    app = Adw.Application(application_id='io.github.pixelmonochrome.Customize')
    app.connect('activate', lambda app: (app.get_active_window() or CustomizerWindow(app)).present())
    return app.run([])


def install_launcher():
    """Register a GNOME application entry for this checkout."""
    directory = Path.home() / '.local/share/applications'
    directory.mkdir(parents=True, exist_ok=True)
    install_app_icon()
    command = str(ROOT / 'bin/pixel-monochrome').replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$').replace('%', '%%')
    launcher = directory / f'{APP_ICON}.desktop'
    launcher.write_text('[Desktop Entry]\nType=Application\nName=Customize Icons\n'
                         'Comment=Wallpaper colors and custom icon foreground/background\n'
                         f'Exec="{command}" --customize\nIcon={APP_ICON}\n'
                         f'StartupWMClass={APP_ICON}\n'
                         'Terminal=false\nCategories=Settings;DesktopSettings;\nKeywords=icons;colors;wallpaper;monochrome;\n')
    return launcher


def install_app_icon():
    """Install a fallback plus matching artwork in existing dynamic themes.

    Future theme builds generate this curated glyph normally. Only the new app
    icon is added here; existing icons and each variant's colors are preserved.
    """
    import json
    icons = Path.home() / '.local/share/icons'
    palette = get_current_palette()
    fallback = icons / 'hicolor/scalable/apps'
    fallback.mkdir(parents=True, exist_ok=True)
    svg = apply_palette(get_app_template(get_active_shape()).format(
        glyph=APP_GLYPHS['customize-icons']), palette)
    fallback_icon = fallback / f'{APP_ICON}.svg'
    if fallback_icon.is_symlink():
        fallback_icon.unlink()
    fallback_icon.write_text(svg)
    if (icons / 'hicolor/index.theme').is_file():
        update_icon_cache(icons / 'hicolor')
    from pixel_monochrome.auto_themer import installed_variant_dirs
    for theme in installed_variant_dirs():
        apps = theme / 'scalable/apps'
        if not apps.is_dir():
            continue
        local_palette = palette
        try:
            state = json.loads((theme / '.auto-state.json').read_text())['palette']
            local_palette = palette.with_overrides(foreground=state['glyph'], background=state['container'])
        except (OSError, ValueError, KeyError, TypeError):
            pass
        svg = apply_palette(get_app_template(get_active_shape(theme.name)).format(
            glyph=APP_GLYPHS['customize-icons']), local_palette)
        for name in ('customize-icons', 'pixel-monochrome-customize', APP_ICON):
            icon = apps / f'{name}.svg'
            if icon.is_symlink():
                icon.unlink()
            icon.write_text(svg)
        update_icon_cache(theme)

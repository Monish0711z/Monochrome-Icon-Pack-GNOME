# SPDX-License-Identifier: GPL-3.0-only
"""
Pixel Monochrome GNOME Shell Theme Builder.
Applies Android 16 Material 3 Expressive (M3X) pill Quick Settings,
thick capsule sliders, rounded surface cards, and dynamic wallpaper recoloring.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

from pixel_monochrome.extractor import (
    MaterialPalette,
    get_current_palette,
    rgb_to_hsl,
    hsl_to_rgb,
    rgb_to_hex,
)

MODULE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = MODULE_DIR / "android16_m3x.css.template"

DEFAULT_SHELL_THEME_DIR = Path.home() / ".themes" / "Pixel-Monochrome"
ALT_SHELL_THEME_DIR = DEFAULT_SHELL_THEME_DIR  # Deprecated, kept for backward compatibility


def derive_color_variants(palette: MaterialPalette) -> dict[str, str]:
    """Derive full Material You M3/M3X tonal color system from palette."""
    # Container hover and active tones
    ch, cs, cl = rgb_to_hsl(*palette.container_rgb)
    hover_l = min(0.96, cl + 0.05)
    active_l = max(0.20, cl - 0.06)
    hover_rgb = hsl_to_rgb(ch, cs, hover_l)
    active_rgb = hsl_to_rgb(ch, cs, active_l)

    # Base wallpaper hue and saturation for tonal surface tinting
    bh, bs, bl = rgb_to_hsl(*palette.base_rgb)
    # Tonal surfaces matching Material You specification:
    surface_rgb = hsl_to_rgb(bh, bs * 0.20, 0.09)
    surface_container_rgb = hsl_to_rgb(bh, bs * 0.25, 0.14)
    surface_high_rgb = hsl_to_rgb(bh, bs * 0.30, 0.19)
    outline_rgb = hsl_to_rgb(bh, bs * 0.25, 0.28)
    on_surface_rgb = hsl_to_rgb(bh, bs * 0.10, 0.93)
    on_surface_var_rgb = hsl_to_rgb(bh, bs * 0.15, 0.72)

    return {
        "@CONTAINER_COLOR@": palette.container_hex,
        "@GLYPH_COLOR@": palette.glyph_hex,
        "@CONTAINER_HOVER@": rgb_to_hex(*hover_rgb),
        "@CONTAINER_ACTIVE@": rgb_to_hex(*active_rgb),
        "@BASE_COLOR@": rgb_to_hex(*palette.base_rgb),
        "@SURFACE_COLOR@": rgb_to_hex(*surface_rgb),
        "@SURFACE_CONTAINER@": rgb_to_hex(*surface_container_rgb),
        "@SURFACE_HIGH@": rgb_to_hex(*surface_high_rgb),
        "@OUTLINE_COLOR@": rgb_to_hex(*outline_rgb),
        "@ON_SURFACE@": rgb_to_hex(*on_surface_rgb),
        "@ON_SURFACE_VARIANT@": rgb_to_hex(*on_surface_var_rgb),
    }


def get_base_gnome_shell_css() -> str:
    """Retrieve the base GNOME Shell stylesheet from the installed system resource."""
    sys_resource = "/usr/share/gnome-shell/gnome-shell-theme.gresource"
    if os.path.exists(sys_resource):
        try:
            cmd = ["gresource", "extract", sys_resource, "/org/gnome/shell/theme/gnome-shell-dark.css"]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            if res.stdout and len(res.stdout) > 5000:
                return res.stdout
        except Exception:
            pass

    raise RuntimeError("The installed GNOME Shell base stylesheet could not be read; optional Shell styling is unavailable.")


def build_shell_css(palette: MaterialPalette | None = None) -> str:
    """Combine base GNOME shell CSS with Android 16 M3X overrides and dynamic colors."""
    if palette is None:
        palette = get_current_palette()

    base_css = get_base_gnome_shell_css()
    template_css = TEMPLATE_PATH.read_text(encoding="utf-8")

    replacements = derive_color_variants(palette)

    # Harmonize any matching blue accent values in the installed base CSS
    if "#3281EA" in base_css or "#3281ea" in base_css:
        base_css = base_css.replace("#3281EA", "@CONTAINER_COLOR@").replace("#3281ea", "@CONTAINER_COLOR@")
        base_css = base_css.replace("#3c87eb", "@CONTAINER_COLOR@")
        base_css = base_css.replace("#478eec", "@CONTAINER_HOVER@")
        base_css = base_css.replace("#5b9aee", "@CONTAINER_ACTIVE@")
        cr, cg, cb = palette.container_rgb
        base_css = base_css.replace("rgba(50, 129, 234,", f"rgba({cr}, {cg}, {cb},")

    # Apply Material You tokens to base CSS
    for placeholder, color in replacements.items():
        base_css = base_css.replace(placeholder, color)

    # Apply Material You tokens to M3X template
    m3x_css = template_css
    for placeholder, color in replacements.items():
        m3x_css = m3x_css.replace(placeholder, color)

    header = f"""/* ===================================================================
 * Pixel Monochrome - GNOME Shell Theme
 * Android 16 Material 3 Expressive (M3X)
 * Dynamic Wallpaper Palette:
 *   Container: {palette.container_hex}
 *   Glyph:     {palette.glyph_hex}
 *   Base:      {rgb_to_hex(*palette.base_rgb)}
 * =================================================================== */
"""
    return f"{header}\n{base_css}\n\n{m3x_css}"


def build_shell_theme(
    theme_dir: Path | None = None,
    palette: MaterialPalette | None = None,
) -> Path:
    """Generate and install Pixel-Monochrome shell theme."""
    target_dir = theme_dir or DEFAULT_SHELL_THEME_DIR

    if palette is None:
        palette = get_current_palette()

    css_content = build_shell_css(palette)

    # 1. Base theme directory
    base_shell_dir = target_dir / "gnome-shell"
    base_shell_dir.mkdir(parents=True, exist_ok=True)
    base_css_file = base_shell_dir / "gnome-shell.css"
    base_css_file.write_text(css_content, encoding="utf-8")

    return target_dir


def recolor_shell_theme(
    palette: MaterialPalette | None = None,
    theme_dir: Path | None = None,
) -> Path:
    """Recolor shell theme and update CSS files."""
    return build_shell_theme(theme_dir=theme_dir, palette=palette)


def is_shell_theme_active(theme_name: str = "Pixel-Monochrome") -> bool:
    """Check if Pixel-Monochrome is the active user-theme."""
    try:
        from gi.repository import Gio
        settings = Gio.Settings.new("org.gnome.shell.extensions.user-theme")
        curr = settings.get_string("name")
        return curr == theme_name
    except Exception:
        try:
            res = subprocess.run(
                ["gsettings", "get", "org.gnome.shell.extensions.user-theme", "name"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            val = res.stdout.strip().strip("'\"")
            return val == theme_name
        except Exception:
            return False


def notify_shell_theme(theme_name: str = "Pixel-Monochrome") -> bool:
    """Live-reload GNOME Shell theme via user-theme extension toggle with zero flicker and no theme name switching."""
    ext_uuid = "user-theme@gnome-shell-extensions.gcampax.github.com"
    # Ensure current theme name is set to theme_name
    try:
        from gi.repository import Gio
        settings = Gio.Settings.new("org.gnome.shell.extensions.user-theme")
        if settings.get_string("name") != theme_name:
            settings.set_string("name", theme_name)
    except Exception:
        pass

    try:
        from gi.repository import Gio
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        proxy = Gio.DBusProxy.new_sync(
            bus,
            Gio.DBusProxyFlags.NONE,
            None,
            "org.gnome.Shell.Extensions",
            "/org/gnome/Shell/Extensions",
            "org.gnome.Shell.Extensions",
            None,
        )
        proxy.DisableExtension("(s)", ext_uuid)
        proxy.EnableExtension("(s)", ext_uuid)
        print(f"[Shell] Live reloaded GNOME Shell theme '{theme_name}' cleanly via DBus.")
        return True
    except Exception:
        try:
            subprocess.run(
                ["gnome-extensions", "disable", ext_uuid],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            subprocess.run(
                ["gnome-extensions", "enable", ext_uuid],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            print(f"[Shell] Live reloaded GNOME Shell theme '{theme_name}' via gnome-extensions CLI.")
            return True
        except Exception as ex:
            print(f"[Shell] Could not reload GNOME Shell user-theme extension: {ex}")
            return False


def activate_shell_theme(theme_name: str = "Pixel-Monochrome") -> bool:
    """Activate Pixel-Monochrome in GNOME Shell user-theme extension."""
    try:
        from gi.repository import Gio
        settings = Gio.Settings.new("org.gnome.shell.extensions.user-theme")
        settings.set_string("name", theme_name)
        notify_shell_theme(theme_name)
        print(f"Activated shell theme: '{theme_name}'")
        return True
    except Exception:
        try:
            subprocess.run(
                ["gsettings", "set", "org.gnome.shell.extensions.user-theme", "name", theme_name],
                check=True,
            )
            notify_shell_theme(theme_name)
            print(f"Activated shell theme '{theme_name}' via gsettings.")
            return True
        except Exception as e:
            print(f"Error activating shell theme: {e}")
            return False


def revert_shell_theme(fallback_theme: str = "") -> bool:
    """Revert GNOME Shell theme to fallback theme."""
    try:
        from gi.repository import Gio
        settings = Gio.Settings.new("org.gnome.shell.extensions.user-theme")
        settings.set_string("name", fallback_theme)
        print(f"Reverted shell theme to: '{fallback_theme}'")
        return True
    except Exception:
        try:
            subprocess.run(
                ["gsettings", "set", "org.gnome.shell.extensions.user-theme", "name", fallback_theme],
                check=True,
            )
            return True
        except Exception:
            return False


def uninstall_shell_theme(theme_dir: Path | None = None, fallback_theme: str = "") -> None:
    """Remove shell theme files and revert GNOME user-theme."""
    target_dir = theme_dir or DEFAULT_SHELL_THEME_DIR
    alt_dir = target_dir.parent / f"{target_dir.name}-Alt"

    if is_shell_theme_active(target_dir.name):
        revert_shell_theme(fallback_theme)

    if target_dir.exists():
        shutil.rmtree(target_dir, ignore_errors=True)
        print(f"Removed shell theme directory: {target_dir}")
    if alt_dir.exists():
        shutil.rmtree(alt_dir, ignore_errors=True)
        print(f"Removed shell alt theme directory: {alt_dir}")

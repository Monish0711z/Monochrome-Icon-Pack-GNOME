# SPDX-License-Identifier: GPL-3.0-only
"""
Pixel Monochrome Theme Builder & Recolor Engine.
Generates compliant Freedesktop icon theme directory with all contexts,
scalable/symbolic variants, aliases, and updates the GTK icon cache.
"""

import json
import os
import re
import shutil
import subprocess
import time
from pixel_monochrome.raster_colors import recolor_embedded_rasters
from pathlib import Path
from pixel_monochrome.extractor import MaterialPalette, get_current_palette
from pixel_monochrome.shapes import (
    get_app_template,
    get_action_status_template,
    get_trash_template,
    get_active_shape,
    normalize_shape,
    SUPPORTED_SHAPES,
)
from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS, APP_ALIASES
from pixel_monochrome.glyphs.places_glyphs import (
    FOLDER_TEMPLATE,
    TRASH_ICONS,
    PLACES_EMBLEMS,
    PLACES_ALIASES,
    get_trash_icons,
)
from pixel_monochrome.glyphs.devices_glyphs import DEVICE_TEMPLATE, DEVICE_GLYPHS, DEVICE_ALIASES
from pixel_monochrome.glyphs.mimetypes_glyphs import MIME_TEMPLATE, MIME_EMBLEMS, MIME_ALIASES
from pixel_monochrome.glyphs.actions_glyphs import ACTION_GLYPHS_512, ACTION_ALIASES
from pixel_monochrome.glyphs.status_glyphs import STATUS_GLYPHS_512, STATUS_ALIASES
from pixel_monochrome.glyphs.categories_glyphs import CATEGORY_GLYPHS_512, CATEGORY_ALIASES
from pixel_monochrome.glyphs.emblems_emotes_glyphs import EMBLEM_GLYPHS_512, EMOTE_GLYPHS_512

DEFAULT_THEME_DIR = Path.home() / ".local" / "share" / "icons" / "Pixel-Monochrome"

# Backward compatibility templates (default to circle)
APP_TEMPLATE = get_app_template("circle")
ACTION_STATUS_TEMPLATE = get_action_status_template("circle")


def generate_index_theme(theme_name: str = "Pixel Monochrome", comment: str | None = None) -> str:
    """Generate index.theme content conforming to Freedesktop icon specification."""
    contexts = [
        ("apps", "Applications"),
        ("places", "Places"),
        ("devices", "Devices"),
        ("mimetypes", "MimeTypes"),
        ("categories", "Categories"),
        ("actions", "Actions"),
        ("status", "Status"),
        ("emblems", "Emblems"),
        ("emotes", "Emotes")
    ]

    symbolic_contexts = [
        ("actions", "Actions"),
        ("apps", "Applications"),
        ("categories", "Categories"),
        ("devices", "Devices"),
        ("emblems", "Emblems"),
        ("emotes", "Emotes"),
        ("mimetypes", "MimeTypes"),
        ("places", "Places"),
        ("status", "Status"),
        ("ui", "UI"),
        ("legacy", "Legacy")
    ]

    dir_list = []
    # Scalable contexts (Full vector for Dock, App Grid, Nautilus grid)
    for ctx, _ in contexts:
        dir_list.append(f"scalable/{ctx}")
    # Symbolic contexts (Standard 16x16 vector for Sidebars, Tray, Headerbars)
    for ctx, _ in symbolic_contexts:
        dir_list.append(f"symbolic/{ctx}")

    directories_str = ",".join(dir_list)
    theme_comment = comment or "Google Pixel Material-You monochrome icon theme for GNOME"

    lines = [
        "[Icon Theme]",
        f"Name={theme_name}",
        f"Comment={theme_comment}",
        "Inherits=Adwaita,Papirus,Tela,hicolor",
        "Example=folder",
        "FollowsColorScheme=true",
        "",
        f"Directories={directories_str}",
        ""
    ]

    # Scalable sections
    for ctx, desc in contexts:
        lines.extend([
            f"[scalable/{ctx}]",
            f"Context={desc}",
            "Size=128",
            "MinSize=16",
            "MaxSize=512",
            "Type=Scalable",
            ""
        ])

    # Symbolic sections
    for ctx, desc in symbolic_contexts:
        lines.extend([
            f"[symbolic/{ctx}]",
            f"Context={desc}",
            "Size=16",
            "MinSize=8",
            "MaxSize=512",
            "Type=Scalable",
            ""
        ])

    return "\n".join(lines)


def apply_palette(svg_text: str, palette: MaterialPalette) -> str:
    """Replace color tokens in SVG text with values from palette."""
    tokens = palette.to_dict()
    for token, val in tokens.items():
        svg_text = svg_text.replace(f"__{token}__", val)
    # Only app tiles have this marker; folders and symbolic glyphs keep their
    # existing silhouettes. Reapply on recolor so switching to light removes it.
    def outline(match):
        element = re.sub(r' stroke(?:-width|-opacity|-linejoin)?="[^"]*"', '', match[2])
        if palette.dark_mode:
            element = element.replace('/>', f'stroke="{palette.glyph_hex}" stroke-width="4" stroke-opacity="0.10" stroke-linejoin="round" />')
        return match[1] + element
    return re.sub(r'(<!-- Material You Container \([^)]*\) -->\s*)(<(?:rect|circle|path)\b[^>]*?/>)',
                  outline, svg_text, count=1)


def populate_symbolic_icons(symbolic_dir: Path) -> None:
    """
    Populate symbolic directory with genuine 16x16 standard GNOME symbolic SVGs.
    Sources from /usr/share/icons/Adwaita/symbolic/ and /usr/share/icons/Papirus/
    so Tweaks and Nautilus sidebars never receive broken or tiny icons.
    """
    adwaita_sym = Path("/usr/share/icons/Adwaita/symbolic")
    if adwaita_sym.exists():
        for sub in adwaita_sym.iterdir():
            if sub.is_dir():
                target_sub = symbolic_dir / sub.name
                target_sub.mkdir(parents=True, exist_ok=True)
                for svg_file in sub.glob("*.svg"):
                    dest = target_sub / svg_file.name
                    if not dest.exists():
                        try:
                            shutil.copy2(svg_file, dest)
                        except Exception:
                            pass

    # Ensure critical Tweaks & Nautilus symbolic icons are present
    papirus_dir = Path("/usr/share/icons/Papirus")
    apps_target = symbolic_dir / "apps"
    apps_target.mkdir(parents=True, exist_ok=True)
    if papirus_dir.exists():
        for sym_file in papirus_dir.glob("16x16/symbolic/apps/*-symbolic.svg"):
            dest = apps_target / sym_file.name
            if not dest.exists():
                try:
                    shutil.copy2(sym_file, dest)
                except Exception:
                    pass

    # Ensure all GNOME Settings symbolic icons (wellbeing, accessibility, privacy, system, etc.) are available
    hicolor_apps = Path("/usr/share/icons/hicolor/scalable/apps")
    if hicolor_apps.exists():
        for sym_file in hicolor_apps.glob("org.gnome.Settings-*-symbolic.svg"):
            dest = apps_target / sym_file.name
            try:
                shutil.copy2(sym_file, dest)
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Auto-themed icon preservation
# ---------------------------------------------------------------------------
# Icons generated at runtime for apps that have no curated glyph.  They live in
# the same scalable/apps folder as everything else, so they must be snapshotted
# before a rebuild wipes that folder, and restored afterwards.


def _read_build_marker(theme_dir: Path) -> str | None:
    """Return the container shape this theme was last built with."""
    try:
        marker = theme_dir / ".shape"
        if marker.is_file():
            return marker.read_text(encoding="utf-8").strip() or None
    except Exception:
        pass
    return None


def _write_build_marker(theme_dir: Path, shape: str) -> None:
    try:
        (theme_dir / ".shape").write_text(shape + "\n", encoding="utf-8")
    except Exception:
        pass


def _write_auto_state(theme_dir: Path, palette: MaterialPalette) -> None:
    try:
        (theme_dir / ".auto-state.json").write_text(
            json.dumps({"palette": {"container": palette.container_hex, "glyph": palette.glyph_hex}}),
            encoding="utf-8",
        )
    except Exception:
        pass


def _snapshot_auto_icons(
    apps_dir: Path, theme_dir: Path
) -> tuple[dict[str, str], dict[str, str], dict[str, str] | None]:
    """Snapshot everything in scalable/apps before a rebuild wipes it.

    Returns ``(real_files, symlinks, previous_palette)`` where ``real_files``
    maps a file name to its text content and ``symlinks`` maps a link name to
    its target.  Anything the rebuild regenerates wins over the snapshot; the
    rest (runtime-themed apps, extra aliases) is restored as-is.
    """
    real_files: dict[str, str] = {}
    symlinks: dict[str, str] = {}
    if apps_dir.is_dir():
        for f in apps_dir.glob("*.svg"):
            try:
                if f.is_symlink():
                    symlinks[f.name] = os.readlink(f)
                else:
                    real_files[f.name] = f.read_text(encoding="utf-8")
            except Exception:
                pass

    previous_palette = None
    try:
        state = theme_dir / ".auto-state.json"
        if state.is_file():
            previous_palette = json.loads(state.read_text(encoding="utf-8")).get("palette")
    except Exception:
        previous_palette = None
    return real_files, symlinks, previous_palette


def _restore_auto_icons(
    apps_dir: Path,
    real_files: dict[str, str],
    symlinks: dict[str, str],
    previous_palette: dict[str, str] | None,
    palette: MaterialPalette,
) -> None:
    """Write the snapshot back (only for names the rebuild did not produce)."""
    old_container = (previous_palette or {}).get("container")
    old_glyph = (previous_palette or {}).get("glyph")
    restored = 0
    for name, text in real_files.items():
        dest = apps_dir / name
        if dest.exists() or dest.is_symlink():
            continue
        text = recolor_embedded_rasters(text, old_container, old_glyph, palette)
        if old_container:
            text = text.replace(old_container, palette.container_hex)
        if old_glyph:
            text = text.replace(old_glyph, palette.glyph_hex)
        try:
            dest.write_text(apply_palette(text, palette), encoding="utf-8")
            restored += 1
        except Exception:
            pass

    for name, target in symlinks.items():
        dest = apps_dir / name
        if dest.exists() or dest.is_symlink():
            continue
        try:
            dest.symlink_to(target)
        except Exception:
            pass

    if restored:
        print(f"Preserved {restored} runtime app icons.")


def build_theme(
    theme_dir: Path | None = None,
    palette: MaterialPalette | None = None,
    shape: str | None = None,
) -> Path:
    """Build or rebuild the complete icon theme with specified shape."""
    target_dir = theme_dir or DEFAULT_THEME_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    # Resolve active shape
    if shape is None:
        dir_name = target_dir.name
        if dir_name.startswith("Pixel-Monochrome-"):
            try:
                shape = normalize_shape(dir_name.replace("Pixel-Monochrome-", ""))
            except Exception:
                shape = get_active_shape()
        else:
            shape = get_active_shape()
    else:
        shape = normalize_shape(shape)

    app_template = get_app_template(shape)
    action_status_template = get_action_status_template(shape)
    trash_icons = get_trash_icons(shape)

    # Purge any lingering symbolic icons from scalable/apps to protect GNOME Settings
    apps_dir = target_dir / "scalable" / "apps"
    if apps_dir.exists():
        for sym in apps_dir.glob("*-symbolic.svg"):
            try:
                sym.unlink()
            except Exception:
                pass

    if palette is None:
        palette = get_current_palette()

    # Auto-themed (non-curated) app icons are generated at runtime by the
    # watcher.  They are not part of APP_GLYPHS, so a rebuild would destroy
    # them and leave every other shape variant without those apps.  Snapshot
    # them here and put them back after the rebuild - re-coloured, and only if
    # the container shape of this theme has not changed.
    apps_dir = target_dir / "scalable" / "apps"
    preserved_icons, preserved_links, previous_palette = _snapshot_auto_icons(apps_dir, target_dir)
    previous_shape = _read_build_marker(target_dir)
    if previous_shape and previous_shape != shape:
        # The container shape changed, so the snapshotted artwork is stale.
        preserved_icons, preserved_links = {}, {}

    print(f"Building Pixel Monochrome icon theme at: {target_dir}")
    print(f"Shape: {shape} ({SUPPORTED_SHAPES[shape]['title']}), Palette: Container={palette.container_hex}, Glyph={palette.glyph_hex}")

    # Remove any old broken fixed-size directories that symlinked to scalable
    for sz in [16, 24, 32, 48, 64, 128, 256, 512]:
        old_size_dir = target_dir / f"{sz}x{sz}"
        if old_size_dir.exists():
            shutil.rmtree(old_size_dir, ignore_errors=True)

    # 1. Write index.theme
    if target_dir.name == "Pixel-Monochrome":
        theme_title = "Pixel Monochrome"
        shape_title = SUPPORTED_SHAPES[shape]["title"]
        theme_desc = f"Google Pixel Material-You monochrome icon theme ({shape_title})"
    else:
        theme_title = target_dir.name.replace("-", " ")
        theme_desc = f"Google Pixel Material-You monochrome icon theme - {SUPPORTED_SHAPES[shape]['title']}"

    index_theme_path = target_dir / "index.theme"
    with open(index_theme_path, "w", encoding="utf-8") as f:
        f.write(generate_index_theme(theme_name=theme_title, comment=theme_desc))

    # 2. Build scalable contexts
    scalable_dir = target_dir / "scalable"
    symbolic_dir = target_dir / "symbolic"

    if scalable_dir.exists():
        shutil.rmtree(scalable_dir, ignore_errors=True)
    if symbolic_dir.exists():
        shutil.rmtree(symbolic_dir, ignore_errors=True)

    contexts = ["apps", "places", "devices", "mimetypes", "categories", "actions", "status", "emblems", "emotes"]
    for ctx in contexts:
        (scalable_dir / ctx).mkdir(parents=True, exist_ok=True)

    # Populate 16x16 GTK symbolic SVGs from Adwaita/Papirus
    populate_symbolic_icons(symbolic_dir)

    # index.theme declares every symbolic context, so they must all exist.
    # GTK warns (and re-scans the theme on lookups) for directories listed in
    # index.theme that are missing on disk.
    for ctx in ("actions", "apps", "categories", "devices", "emblems",
                "emotes", "mimetypes", "places", "status", "ui", "legacy"):
        (symbolic_dir / ctx).mkdir(parents=True, exist_ok=True)

    # --- Apps ---
    apps_target = scalable_dir / "apps"
    for name, glyph in APP_GLYPHS.items():
        raw_svg = app_template.format(glyph=glyph)
        colored_svg = apply_palette(raw_svg, palette)
        with open(apps_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    # App Aliases / Symlinks
    for alias, canonical in APP_ALIASES.items():
        if alias != canonical and canonical in APP_GLYPHS:
            link_path = apps_target / f"{alias}.svg"
            if link_path.is_symlink() or link_path.exists():
                try:
                    link_path.unlink()
                except Exception:
                    pass
            try:
                link_path.symlink_to(f"{canonical}.svg")
            except Exception:
                pass

    # Put the auto-generated app icons back and record the shape/palette this
    # theme was built with (used by notify + shape resolution).
    _restore_auto_icons(apps_target, preserved_icons, preserved_links, previous_palette, palette)
    _write_auto_state(target_dir, palette)
    _write_build_marker(target_dir, shape)

    # --- Places (Folders & Trash) ---
    places_target = scalable_dir / "places"

    # Named place folders
    for name, emblem in PLACES_EMBLEMS.items():
        raw_svg = FOLDER_TEMPLATE.format(emblem=emblem)
        colored_svg = apply_palette(raw_svg, palette)
        with open(places_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    # Standalone trash icons
    for name, trash_svg in trash_icons.items():
        colored_svg = apply_palette(trash_svg, palette)
        with open(places_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    for alias, canonical in PLACES_ALIASES.items():
        if alias != canonical and (canonical in PLACES_EMBLEMS or canonical in TRASH_ICONS):
            link_path = places_target / f"{alias}.svg"
            if link_path.is_symlink() or link_path.exists():
                try:
                    link_path.unlink()
                except Exception:
                    pass
            try:
                link_path.symlink_to(f"{canonical}.svg")
            except Exception:
                pass

    # --- Devices ---
    devices_target = scalable_dir / "devices"
    for name, glyph in DEVICE_GLYPHS.items():
        template = DEVICE_TEMPLATE
        if name == "drive-harddisk":
            # This icon is also used in the dock and must honor the customizer's
            # exact colors. Keep other device icons on their existing tokens.
            template = template.replace("__DEVICE_BODY__", "__CONTAINER_COLOR__").replace(
                "__DEVICE_GLYPH__", "__GLYPH_COLOR__")
        raw_svg = template.format(glyph=glyph)
        colored_svg = apply_palette(raw_svg, palette)
        with open(devices_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    for alias, canonical in DEVICE_ALIASES.items():
        if alias != canonical and canonical in DEVICE_GLYPHS:
            link_path = devices_target / f"{alias}.svg"
            if link_path.is_symlink() or link_path.exists():
                try:
                    link_path.unlink()
                except Exception:
                    pass
            try:
                link_path.symlink_to(f"{canonical}.svg")
            except Exception:
                pass

    # --- Mimetypes ---
    mimes_target = scalable_dir / "mimetypes"
    for name, emblem in MIME_EMBLEMS.items():
        raw_svg = MIME_TEMPLATE.format(emblem=emblem)
        colored_svg = apply_palette(raw_svg, palette)
        with open(mimes_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    for alias, canonical in MIME_ALIASES.items():
        if alias != canonical and canonical in MIME_EMBLEMS:
            link_path = mimes_target / f"{alias}.svg"
            if link_path.is_symlink() or link_path.exists():
                try:
                    link_path.unlink()
                except Exception:
                    pass
            try:
                link_path.symlink_to(f"{canonical}.svg")
            except Exception:
                pass

    # --- Actions ---
    actions_target = scalable_dir / "actions"
    for name, glyph in ACTION_GLYPHS_512.items():
        raw_svg = action_status_template.format(glyph=glyph)
        colored_svg = apply_palette(raw_svg, palette)
        with open(actions_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    for alias, canonical in ACTION_ALIASES.items():
        if alias != canonical and canonical in ACTION_GLYPHS_512:
            link_path = actions_target / f"{alias}.svg"
            if link_path.is_symlink() or link_path.exists():
                try:
                    link_path.unlink()
                except Exception:
                    pass
            try:
                link_path.symlink_to(f"{canonical}.svg")
            except Exception:
                pass

    # --- Status ---
    status_target = scalable_dir / "status"
    for name, glyph in STATUS_GLYPHS_512.items():
        raw_svg = action_status_template.format(glyph=glyph)
        colored_svg = apply_palette(raw_svg, palette)
        with open(status_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    for alias, canonical in STATUS_ALIASES.items():
        if alias != canonical and canonical in STATUS_GLYPHS_512:
            link_path = status_target / f"{alias}.svg"
            if link_path.is_symlink() or link_path.exists():
                try:
                    link_path.unlink()
                except Exception:
                    pass
            try:
                link_path.symlink_to(f"{canonical}.svg")
            except Exception:
                pass

    # --- Categories ---
    categories_target = scalable_dir / "categories"
    for name, glyph in CATEGORY_GLYPHS_512.items():
        raw_svg = app_template.format(glyph=glyph)
        colored_svg = apply_palette(raw_svg, palette)
        with open(categories_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    for alias, canonical in CATEGORY_ALIASES.items():
        if alias != canonical and canonical in CATEGORY_GLYPHS_512:
            link_path = categories_target / f"{alias}.svg"
            if link_path.is_symlink() or link_path.exists():
                try:
                    link_path.unlink()
                except Exception:
                    pass
            try:
                link_path.symlink_to(f"{canonical}.svg")
            except Exception:
                pass

    # --- Emblems & Emotes ---
    emblems_target = scalable_dir / "emblems"
    for name, glyph in EMBLEM_GLYPHS_512.items():
        raw_svg = action_status_template.format(glyph=glyph)
        colored_svg = apply_palette(raw_svg, palette)
        with open(emblems_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    emotes_target = scalable_dir / "emotes"
    for name, glyph in EMOTE_GLYPHS_512.items():
        raw_svg = app_template.format(glyph=glyph)
        colored_svg = apply_palette(raw_svg, palette)
        with open(emotes_target / f"{name}.svg", "w", encoding="utf-8") as f:
            f.write(colored_svg)

    # 3. Update GTK icon cache
    update_icon_cache(target_dir)
    return target_dir


def update_icon_cache(theme_dir: Path) -> bool:
    """Run gtk-update-icon-cache on the theme directory."""
    try:
        cmd = ["gtk-update-icon-cache", "-f", "-t", str(theme_dir)]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0:
            print(f"Successfully updated icon cache for: {theme_dir.name}")
            # Bump mtime on index.theme, icon-theme.cache and theme directory to signal GNOME and GTK
            index_file = theme_dir / "index.theme"
            if index_file.exists():
                os.utime(index_file, None)
            cache_file = theme_dir / "icon-theme.cache"
            if cache_file.exists():
                os.utime(cache_file, None)
            os.utime(theme_dir, None)
            return True
        else:
            print(f"Warning: gtk-update-icon-cache returned {res.returncode}: {res.stderr}")
            return False
    except Exception as e:
        print(f"Error running gtk-update-icon-cache: {e}")
        return False


def recolor_theme(
    palette: MaterialPalette,
    theme_dir: Path | None = None,
    shape: str | None = None,
) -> Path:
    """Recolor theme SVGs and update cache."""
    target_dir = theme_dir or DEFAULT_THEME_DIR
    return build_theme(target_dir, palette, shape=shape)


def build_all_shape_variants(palette: MaterialPalette | None = None) -> list[Path]:
    """Build all supported shape variants as standalone themes in ~/.local/share/icons, including Pixel-Monochrome-Circle."""
    if palette is None:
        palette = get_current_palette()
    built = []

    # 1. Build all individual shape variants (Circle, Squircle, Rounded-Square, Pebble, etc.)
    for shape_key in SUPPORTED_SHAPES:
        parts = [p.capitalize() for p in shape_key.split("-")]
        variant_name = f"Pixel-Monochrome-{'-'.join(parts)}"
        v_dir = Path.home() / ".local" / "share" / "icons" / variant_name
        build_theme(v_dir, palette=palette, shape=shape_key)
        built.append(v_dir)

    # 2. Also build the primary Pixel-Monochrome theme using the currently active shape
    active_shape = get_active_shape()
    build_theme(DEFAULT_THEME_DIR, palette=palette, shape=active_shape)
    built.append(DEFAULT_THEME_DIR)

    return built


def recolor_all_installed_variants(palette: MaterialPalette | None = None) -> None:
    """Recolor all installed Pixel-Monochrome* shape variants with the given palette."""
    if palette is None:
        palette = get_current_palette()

    icons_dir = Path.home() / ".local" / "share" / "icons"
    from pixel_monochrome.auto_themer import installed_variant_dirs
    for d in installed_variant_dirs():
        if d.is_dir():
            shape = get_active_shape(d.name)
            recolor_theme(palette, d, shape=shape)


def notify_gnome_shell(theme_dir: Path | None = None) -> None:
    """
    Trigger GTK and GNOME Shell to reload icon cache cleanly without leaving the user on a different theme.
    Flushes StTextureCache by a fast momentary (60ms) toggle to a sibling Pixel-Monochrome theme and immediately back.
    """
    target_dir = theme_dir or DEFAULT_THEME_DIR
    update_icon_cache(target_dir)

    try:
        from gi.repository import Gio
        settings = Gio.Settings.new('org.gnome.desktop.interface')
        curr = settings.get_string('icon-theme')
        if not curr or not curr.startswith('Pixel-Monochrome'):
            return

        # Pick a sibling that is built with the *same* container shape.  The
        # toggle only exists to evict the shell texture cache; switching to a
        # differently-shaped theme (the old behaviour) made every icon render
        # with that other shape while the theme was off - which is exactly how
        # a Pebble/Hexagon user ended up staring at circle icons.
        icons_dir = Path.home() / ".local" / "share" / "icons"
        curr_dir = icons_dir / curr
        curr_shape = get_active_shape(curr)
        if not _read_build_marker(curr_dir):
            _write_build_marker(curr_dir, curr_shape)

        candidates = [
            d.name
            for d in icons_dir.glob("Pixel-Monochrome*")
            if d.is_dir() and d.name != curr and not d.name.endswith("-Alt")
            and _read_build_marker(d) == curr_shape
        ]
        if not candidates:
            print("[Notify] No same-shape sibling theme to toggle to; skipping cache eviction.")
            return

        sibling = candidates[0]

        # Fast momentary toggle to force StTextureCache to evict old textures and reload new ones
        settings.set_string('icon-theme', sibling)
        time.sleep(0.06)
        settings.set_string('icon-theme', curr)
        print(f"[Notify] Evicted StTextureCache via momentary sibling toggle ({sibling} -> {curr}).")
    except Exception as e:
        print(f"Could not signal GNOME Shell: {e}")

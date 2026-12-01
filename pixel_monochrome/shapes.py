# SPDX-License-Identifier: GPL-3.0-only
"""
Pixel Monochrome Icon Shapes Engine.
Provides support for multiple container shapes:
  - circle: Classic Google Pixel / Android stock circle (Default)
  - squircle: Apple macOS & iOS continuous curved square (macOS squircle)
  - rounded-square: Modern Android / OneUI rounded square
  - teardrop: Android adaptive teardrop container
  - hexagon: Smooth rounded 6-sided polygon container
  - pebble: Android 16 Expressive organic 4-pill cushion
  - square: Subtle rounded square container
"""

import json
import os
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "pixel-monochrome"
CONFIG_FILE = CONFIG_DIR / "config.json"

SUPPORTED_SHAPES: dict[str, dict[str, str]] = {
    "circle": {
        "title": "Circle",
        "desc": "Classic Google Pixel circular container (Default)",
        "svg": '<circle cx="256" cy="256" r="216" fill="{fill}"{opacity_str} />',
    },
    "squircle": {
        "title": "Squircle (macOS)",
        "desc": "Apple macOS & iOS continuous curved square",
        "svg": '<path d="M 256 40 C 352 40 402 44 438 80 C 474 116 472 166 472 256 C 472 346 474 396 438 432 C 402 468 352 472 256 472 C 160 472 110 468 74 432 C 38 396 40 346 40 256 C 40 166 38 116 74 80 C 110 44 160 40 256 40 Z" fill="{fill}"{opacity_str} />',
    },
    "rounded-square": {
        "title": "Rounded Square",
        "desc": "Modern Android / OneUI rounded square (rx=64)",
        "svg": '<rect x="40" y="40" width="432" height="432" rx="64" ry="64" fill="{fill}"{opacity_str} />',
    },
    "teardrop": {
        "title": "Teardrop",
        "desc": "Android adaptive teardrop container",
        "svg": '<path d="M 256 40 H 400 A 72 72 0 0 1 472 112 V 256 A 216 216 0 0 1 256 472 A 216 216 0 0 1 40 256 A 216 216 0 0 1 256 40 Z" fill="{fill}"{opacity_str} />',
    },
    "hexagon": {
        "title": "Hexagon",
        "desc": "Smooth rounded hexagon container",
        "svg": '<path d="M 224.8 58.0 Q 256.0 40.0 287.2 58.0 L 411.9 130.0 Q 443.1 148.0 443.1 184.0 L 443.1 328.0 Q 443.1 364.0 411.9 382.0 L 287.2 454.0 Q 256.0 472.0 224.8 454.0 L 100.1 382.0 Q 68.9 364.0 68.9 328.0 L 68.9 184.0 Q 68.9 148.0 100.1 130.0 Z" fill="{fill}"{opacity_str} />',
    },
    "pebble": {
        "title": "Pebble",
        "desc": "Android 16 Expressive organic 4-pill cushion (rx=132)",
        "svg": '<rect x="40" y="40" width="432" height="432" rx="132" ry="132" fill="{fill}"{opacity_str} />',
    },
    "square": {
        "title": "Square",
        "desc": "Subtle rounded square container (rx=32)",
        "svg": '<rect x="40" y="40" width="432" height="432" rx="32" ry="32" fill="{fill}"{opacity_str} />',
    },
}

SHAPE_ALIASES: dict[str, str] = {
    "macos": "squircle",
    "apple": "squircle",
    "ios": "squircle",
    "round": "circle",
    "pixel": "circle",
    "round-square": "rounded-square",
    "roundedsquare": "rounded-square",
    "hex": "hexagon",
    "pillow": "pebble",
    "cushion": "pebble",
}


def normalize_shape(shape_name: str | None) -> str:
    """Normalize any shape name or alias to canonical form."""
    if not shape_name:
        return "circle"
    s = str(shape_name).strip().lower()
    if s in SHAPE_ALIASES:
        return SHAPE_ALIASES[s]
    if s in SUPPORTED_SHAPES:
        return s
    raise ValueError(f"Unknown shape '{shape_name}'. Supported shapes: {', '.join(SUPPORTED_SHAPES.keys())}")


def get_container_svg(shape_name: str = "circle", fill: str = "__CONTAINER_COLOR__", opacity: float | None = None) -> str:
    """Generate SVG element for container shape."""
    shape = normalize_shape(shape_name)
    opacity_str = f' opacity="{opacity}"' if opacity is not None else ""
    tmpl = SUPPORTED_SHAPES[shape]["svg"]
    return tmpl.format(fill=fill, opacity_str=opacity_str)


def get_app_template(shape_name: str = "circle") -> str:
    """Generate base APP_TEMPLATE SVG for application icons."""
    container = get_container_svg(shape_name, fill="__CONTAINER_COLOR__")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 512 512" width="100%" height="100%">
  <!-- Material You Container ({shape_name}) -->
  {container}
  <!-- Inner Glyph -->
  <g fill="__GLYPH_COLOR__" stroke="__GLYPH_COLOR__">
    {{glyph}}
  </g>
</svg>"""


def get_action_status_template(shape_name: str = "circle") -> str:
    """Generate ACTION_STATUS_TEMPLATE SVG with subtle transparent container."""
    container = get_container_svg(shape_name, fill="__CONTAINER_COLOR__", opacity=0.35)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 512 512" width="100%" height="100%">
  <!-- Container ({shape_name}) -->
  {container}
  <g fill="__GLYPH_COLOR__" stroke="__GLYPH_COLOR__">
    {{glyph}}
  </g>
</svg>"""


def get_trash_template(shape_name: str = "circle") -> str:
    """Generate TRASH_TEMPLATE SVG with container matching current shape."""
    container = get_container_svg(shape_name, fill="__CONTAINER_COLOR__")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%">
  <!-- Container ({shape_name}) -->
  {container}
  <!-- Trash Can Body & Lid -->
  <g fill="none" stroke="__GLYPH_COLOR__" stroke-linejoin="round">
    <!-- Bin Body -->
    <path d="M 180 195 L 195 385 C 197 400 208 412 224 412 H 288 C 304 412 315 400 317 385 L 332 195" stroke-width="26" stroke-linecap="round" />
    <!-- Lid Rim -->
    <line x1="152" y1="195" x2="360" y2="195" stroke-width="26" stroke-linecap="round" />
    <!-- Lid Handle -->
    <path d="M 220 195 V 165 C 220 157 228 150 236 150 H 276 C 284 150 292 157 292 165 V 195" stroke-width="24" stroke-linecap="round" />
    <!-- Inner Ribs -->
    <line x1="228" y1="240" x2="234" y2="365" stroke-width="20" stroke-linecap="round" />
    <line x1="256" y1="240" x2="256" y2="365" stroke-width="20" stroke-linecap="round" />
    <line x1="284" y1="240" x2="278" y2="365" stroke-width="20" stroke-linecap="round" />
    {{extra}}
  </g>
</svg>"""


def _shape_from_theme_dir(theme_dir: Path) -> str | None:
    """Read the shape a theme was actually *built* with (marker written by the builder)."""
    try:
        marker = Path(theme_dir) / ".shape"
        if marker.is_file():
            return normalize_shape(marker.read_text(encoding="utf-8").strip())
    except Exception:
        pass
    return None


def _config_shape() -> str | None:
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if data.get("shape"):
                return normalize_shape(data["shape"])
    except Exception:
        pass
    return None


def get_active_shape(theme_name: str | None = None) -> str:
    """Resolve the container shape that is *actually* in use.

    Resolution order:
      1. an explicit ``Pixel-Monochrome-<shape>`` theme name;
      2. the shape the named theme was built with (its ``.shape`` marker);
      3. the theme currently selected in GNOME;
      4. the shape stored in config.json;
      5. ``circle``.

    The GNOME selection must win over config.json: picking a variant in
    Tweaks/Settings never touches config.json, and trusting the stale config
    is what used to regenerate icons as circles.
    """
    icons_dir = Path.home() / ".local" / "share" / "icons"

    if theme_name and "Pixel-Monochrome-" in theme_name:
        suffix = theme_name.split("Pixel-Monochrome-", 1)[1].removesuffix("-Alt").lower()
        try:
            return normalize_shape(suffix)
        except Exception:
            pass

    if theme_name:
        shape = _shape_from_theme_dir(icons_dir / theme_name)
        if shape:
            return shape

    # GNOME desktop interface icon-theme name
    try:
        from gi.repository import Gio

        settings = Gio.Settings.new("org.gnome.desktop.interface")
        curr = settings.get_string("icon-theme")
    except Exception:
        curr = None

    if curr and curr.startswith("Pixel-Monochrome-"):
        suffix = curr.split("Pixel-Monochrome-", 1)[1].removesuffix("-Alt").lower()
        try:
            return normalize_shape(suffix)
        except Exception:
            pass

    if curr:
        shape = _shape_from_theme_dir(icons_dir / curr)
        if shape:
            return shape

    return _config_shape() or "circle"


def set_active_shape(shape_name: str) -> str:
    """Save active shape to config.json."""
    canonical = normalize_shape(shape_name)
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    cfg = {}
    if CONFIG_FILE.exists():
        try:
            cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            cfg = {}
    cfg["shape"] = canonical
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    return canonical


def _load_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_config(cfg: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def get_color_overrides() -> tuple[str | None, str | None]:
    """Return the user's pinned ``(foreground, background)`` colours.

    Either entry is ``None`` when the user has not pinned it, in which case that
    colour keeps following the wallpaper.
    """
    cfg = _load_config()
    return cfg.get("foreground") or None, cfg.get("background") or None


def get_color_preferences() -> dict:
    """Return validated preferences, including defaults for older configs."""
    cfg = _load_config()
    index = cfg.get("wallpaper_color", 0)
    if type(index) is not int or not 0 <= index < 5:
        index = 0
    scheme = cfg.get("scheme", "system")
    if scheme not in ("light", "dark", "system"):
        scheme = "system"
    return {"wallpaper_color": index, "scheme": scheme,
            "foreground": cfg.get("foreground") or None,
            "background": cfg.get("background") or None}


def set_color_preferences(wallpaper_color: int = 0, scheme: str = "system",
                          foreground: str | None = None,
                          background: str | None = None) -> None:
    """Save a complete color selection without disturbing shape settings.

    None releases that channel back to the wallpaper; explicit colors take
    priority over the ranked wallpaper color and survive wallpaper changes.
    """
    from pixel_monochrome.extractor import normalize_hex_color
    if type(wallpaper_color) is not int or not 0 <= wallpaper_color < 5:
        raise ValueError("Wallpaper color must be between 0 and 4")
    if scheme not in ("light", "dark", "system"):
        raise ValueError("Scheme must be light, dark or system")
    fg = normalize_hex_color(foreground) if foreground is not None else None
    bg = normalize_hex_color(background) if background is not None else None
    cfg = _load_config()
    cfg.update(wallpaper_color=wallpaper_color, scheme=scheme)
    for key, value in (("foreground", fg), ("background", bg)):
        if value is None:
            cfg.pop(key, None)
        else:
            cfg[key] = value
    _save_config(cfg)


def set_color_overrides(
    foreground: str | None = None,
    background: str | None = None,
    clear: bool = False,
) -> tuple[str | None, str | None]:
    """Persist (or clear) the manual foreground/background colours.

    ``foreground`` is the glyph colour, ``background`` the container colour.
    Returns the resulting ``(foreground, background)`` pair.
    """
    cfg = _load_config()
    if clear:
        cfg.pop("foreground", None)
        cfg.pop("background", None)
    else:
        if foreground is not None:
            cfg["foreground"] = foreground
        if background is not None:
            cfg["background"] = background
    _save_config(cfg)
    return get_color_overrides()

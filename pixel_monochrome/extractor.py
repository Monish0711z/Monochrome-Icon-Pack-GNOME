# SPDX-License-Identifier: GPL-3.0-only
"""
Material You color extractor and palette generator.

Extracts a dominant harmonious accent color from GNOME wallpapers and derives
dual-tone Pixel Monochrome palettes.

Extraction method (deterministic, offline, no extra dependencies)
-----------------------------------------------------------------
The wallpaper is area-averaged down to a small fixed grid (BOX resampling), so
every sample stands for a roughly equal share of the image.  Samples are then
classified:

* near-black / near-white samples are ignored (they carry no usable accent),
* low-saturation samples ("neutral") only contribute to a fallback lightness,
* chromatic samples are bucketed by hue (15 degrees per bucket) and accumulate
  a *vibrancy weight* (saturation, gently damped toward mid-lightness).

The winning bucket is chosen by total weight -- i.e. by represented AREA, not by
the single most vivid pixel -- and the returned color is the weighted mean color
of that bucket, clamped to a usable saturation/lightness range.

Tradeoffs:
* Area-weighted buckets make the result stable against JPEG noise and one-off
  vivid pixels, at the cost of not always surfacing a tiny accent region.
* A bucket is 15 degrees wide, so a hue that straddles a boundary can shift by
  up to ~7.5 degrees between two similar wallpapers; this is deterministic and
  visually minor.
* Grayscale / low-color wallpapers fall back to a neutral (achromatic) tone
  rather than an arbitrary hue, which yields neutral gray containers.

Palette method
--------------
Chroma is ramped from the base saturation: achromatic wallpapers produce neutral
gray containers, chromatic wallpapers produce pastel/tonal containers.  Light and
dark variants use fixed container/glyph lightness tones so glyph/container
contrast stays readable regardless of the wallpaper hue or saturation.
"""

import colorsys
import os
import urllib.parse
from PIL import Image

try:
    from gi.repository import Gio
    HAS_GIO = True
except ImportError:
    HAS_GIO = False


# Documented fallback accent (Material You blue) used when no wallpaper can be
# read, or when the image cannot be decoded.
DEFAULT_ACCENT_RGB: tuple[int, int, int] = (82, 130, 160)

# --- Extraction tuning -------------------------------------------------------
_SAMPLE_SIZE = 96               # area-averaged grid; 9216 samples
_L_MIN, _L_MAX = 0.12, 0.94     # ignore near-black / near-white samples
_CHROMA_MIN = 0.12              # saturation needed to count as "chromatic"
_MIN_CHROMA_FRACTION = 0.02     # <2% chromatic samples -> treat as low-color
_HUE_BUCKETS = 24               # 15 degrees per bucket
_OUT_S_MIN, _OUT_S_MAX = 0.25, 0.85
_OUT_L_MIN, _OUT_L_MAX = 0.35, 0.72


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    hex_str = hex_str.lstrip('#')
    if len(hex_str) == 3:
        hex_str = ''.join(c * 2 for c in hex_str)
    return int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)


def normalize_hex_color(value: str) -> str:
    """Validate and canonicalise a ``#rgb`` / ``#rrggbb`` colour string.

    Raises ``ValueError`` with a friendly message for anything else.
    """
    if value is None:
        raise ValueError("no colour given")
    raw = value.strip().lstrip('#')
    if len(raw) == 3:
        raw = ''.join(c * 2 for c in raw)
    if len(raw) != 6 or any(c not in '0123456789abcdefABCDEF' for c in raw):
        raise ValueError(
            f"'{value}' is not a valid hex colour (use e.g. #1a1b23 or #fff)"
        )
    return '#' + raw.lower()


def hsl_to_rgb(h: float, s: float, l: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def rgb_to_hsl(r: int, g: int, b: int) -> tuple[float, float, float]:
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    return h, s, l


def get_gnome_wallpaper_path() -> str | None:
    """Retrieve the active GNOME wallpaper path from GSettings."""
    if not HAS_GIO:
        return None

    try:
        interface_settings = Gio.Settings.new('org.gnome.desktop.interface')
        color_scheme = interface_settings.get_string('color-scheme')
        bg_settings = Gio.Settings.new('org.gnome.desktop.background')

        uri = None
        if color_scheme == 'prefer-dark':
            uri = bg_settings.get_string('picture-uri-dark')

        if not uri or uri == '':
            uri = bg_settings.get_string('picture-uri')

        if uri and uri.startswith('file://'):
            path = urllib.parse.unquote(urllib.parse.urlparse(uri).path)
            if os.path.exists(path):
                return path
        elif uri and os.path.exists(uri):
            return uri
    except Exception as e:
        print(f"Notice: Could not read GNOME settings: {e}")

    return None


def _resolve_dark_mode() -> bool:
    """
    Decide whether to generate the dark palette variant.

    ``PIXEL_MONOCHROME_SCHEME`` may be ``light`` or ``dark`` to force a mode.
    Otherwise use the customizer's saved Light, Dark or Follow system choice.
    New installations follow the system appearance until explicitly overridden.
    """
    env = os.environ.get("PIXEL_MONOCHROME_SCHEME", "").strip().lower()
    if env in ("light", "dark"):
        return env == "dark"
    from pixel_monochrome.shapes import get_color_preferences
    scheme = get_color_preferences()["scheme"]
    return is_dark_color_scheme() if scheme == "system" else scheme == "dark"


def is_dark_color_scheme() -> bool:
    """Return True when GNOME is set to the dark color scheme."""
    if not HAS_GIO:
        return False
    try:
        settings = Gio.Settings.new('org.gnome.desktop.interface')
        return settings.get_string('color-scheme') == 'prefer-dark'
    except Exception:
        return False


def _sample_weight(s: float, l: float) -> float:
    """Vibrancy weight: favour saturated, mid-lightness samples."""
    lightness_pref = max(0.1, 1.0 - abs(l - 0.5) * 1.4)
    return s * lightness_pref


def extract_dominant_color_from_image(image_path: str) -> tuple[int, int, int]:
    """
    Extract a representative dominant chromatic color from an image.

    Returns ``DEFAULT_ACCENT_RGB`` if the file cannot be decoded, and a neutral
    (achromatic) mid tone for grayscale / low-color wallpapers.
    """
    return extract_wallpaper_colors(image_path, limit=1)[0]


def extract_wallpaper_colors(image_path: str, limit: int = 5) -> list[tuple[int, int, int]]:
    """Rank actual wallpaper hues by area/vibrancy, retaining distinct choices.

    Nearby hue buckets are suppressed rather than shown as duplicate swatches.
    The first choice preserves the existing dominant-color selection.
    """
    if limit < 1:
        raise ValueError("limit must be positive")
    try:
        with Image.open(image_path) as im:
            img = im.convert('RGB').resize(
                (_SAMPLE_SIZE, _SAMPLE_SIZE), Image.Resampling.BOX
            )
            # Flat RGB byte buffer; avoids the deprecated Image.getdata() and is
            # faster than building a Python list of tuples.
            data = img.tobytes()
    except Exception as e:
        print(f"Error analyzing image {image_path}: {e}")
        return [DEFAULT_ACCENT_RGB]

    total = len(data) // 3
    if total == 0:
        return [DEFAULT_ACCENT_RGB]

    # Accumulators per hue bucket: [mass, r, g, b, h, s, l] (all weighted).
    buckets: dict[int, list[float]] = {}
    neutral_l_sum = 0.0
    neutral_weight = 0.0
    chromatic = 0

    for i in range(0, len(data), 3):
        r, g, b = data[i], data[i + 1], data[i + 2]
        h, s, l = rgb_to_hsl(r, g, b)
        if l < _L_MIN or l > _L_MAX:
            continue
        if s < _CHROMA_MIN:
            neutral_l_sum += l
            neutral_weight += 1.0
            continue

        chromatic += 1
        w = _sample_weight(s, l)
        idx = int(h * _HUE_BUCKETS) % _HUE_BUCKETS
        acc = buckets.get(idx)
        if acc is None:
            acc = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
            buckets[idx] = acc
        acc[0] += w
        acc[1] += w * r
        acc[2] += w * g
        acc[3] += w * b
        acc[4] += w * h
        acc[5] += w * s
        acc[6] += w * l

    if not buckets or chromatic < _MIN_CHROMA_FRACTION * total:
        # Grayscale / low-color wallpaper: deterministic neutral tone.
        l = (neutral_l_sum / neutral_weight) if neutral_weight > 0 else 0.5
        l = min(0.75, max(0.35, l))
        return [hsl_to_rgb(0.0, 0.0, l)]

    colors, hues = [], []
    for bucket in sorted(buckets.values(), key=lambda a: a[0], reverse=True):
        mass = bucket[0]
        h, s, l = bucket[4] / mass, bucket[5] / mass, bucket[6] / mass
        if any(min(abs(h - other), 1 - abs(h - other)) < 1 / 12 for other in hues):
            continue
        hues.append(h)
        colors.append(hsl_to_rgb(h, min(_OUT_S_MAX, max(_OUT_S_MIN, s)),
                                min(_OUT_L_MAX, max(_OUT_L_MIN, l))))
        if len(colors) >= limit:
            break
    return colors


class MaterialPalette:
    """Represents a full Material You / Pixel Monochrome color palette."""

    def __init__(self, base_rgb: tuple[int, int, int], dark_mode: bool = False):
        self.base_rgb = base_rgb
        self.dark_mode = bool(dark_mode)
        self.h, self.s, self.l = rgb_to_hsl(*base_rgb)

        # Chroma ramp: fully achromatic bases (s <= 0) produce neutral gray
        # containers; typical wallpapers (~0.35 saturation) reach full chroma.
        chroma = max(0.0, min(1.0, self.s / 0.35))
        container_s = 0.34 * chroma
        tab_s = min(0.55, container_s * 1.1)

        # Fixed tonal lightness keeps glyph/container contrast readable for any
        # hue/saturation. Both tones share the wallpaper hue; restrained chroma
        # keeps the result monochromatic instead of adding an unrelated blue.
        # These are custom HSL tones, not Google's HCT/Monet palette algorithm.
        if self.dark_mode:
            glyph_s = 0.38 * chroma
            container_l, glyph_l = 0.14, 0.90
            # Folder silhouettes sit directly on Files' dark surface, without
            # an enclosing app tile. Keep them visible and their emblems dark.
            folder_body_l, folder_tab_l, folder_glyph_l = 0.72, 0.60, 0.16
            mime_body_l, mime_fold_l, mime_glyph_l = 0.17, 0.27, 0.90
            device_body_l, device_glyph_l = 0.24, 0.90
        else:
            glyph_s = 0.38 * chroma
            container_l, glyph_l = 0.87, 0.18
            folder_body_l, folder_tab_l, folder_glyph_l = 0.80, 0.72, 0.18
            mime_body_l, mime_fold_l, mime_glyph_l = 0.90, 0.78, 0.18
            device_body_l, device_glyph_l = 0.82, 0.18

        # Near-charcoal app tiles carry only a whisper of the wallpaper hue.
        # Keep this separate from folder/mimetype chroma: those silhouettes
        # still need their existing visibility on dark file-manager surfaces.
        app_s = 0.10 * chroma if self.dark_mode else container_s
        self.container_rgb = hsl_to_rgb(self.h, app_s, container_l)
        self.glyph_rgb = hsl_to_rgb(self.h, glyph_s, glyph_l)

        # Folder colors: base body, folder tab/back, folder emblem.
        self.folder_body_rgb = hsl_to_rgb(self.h, container_s, folder_body_l)
        self.folder_tab_rgb = hsl_to_rgb(self.h, tab_s, folder_tab_l)
        self.folder_glyph_rgb = hsl_to_rgb(self.h, glyph_s, folder_glyph_l)

        # Mimetype colors.
        self.mime_body_rgb = hsl_to_rgb(self.h, container_s * 0.6, mime_body_l)
        self.mime_fold_rgb = hsl_to_rgb(self.h, container_s, mime_fold_l)
        self.mime_glyph_rgb = hsl_to_rgb(self.h, glyph_s, mime_glyph_l)

        # Device colors.
        self.device_body_rgb = self.container_rgb if self.dark_mode else hsl_to_rgb(self.h, container_s, device_body_l)
        self.device_glyph_rgb = hsl_to_rgb(self.h, glyph_s, device_glyph_l)

    @property
    def container_hex(self) -> str:
        return rgb_to_hex(*self.container_rgb)

    @property
    def glyph_hex(self) -> str:
        return rgb_to_hex(*self.glyph_rgb)

    def with_overrides(
        self,
        foreground: str | None = None,
        background: str | None = None,
    ) -> "MaterialPalette":
        """Return a copy with user-pinned foreground/background colours applied.

        The automatic channels retain the wallpaper hue. Only explicitly pinned
        colors change, so a custom background does not also pin the foreground.
        """
        fg = normalize_hex_color(foreground) if foreground else None
        bg = normalize_hex_color(background) if background else None

        palette = MaterialPalette(tuple(self.base_rgb), dark_mode=self.dark_mode)

        if bg:
            palette.container_rgb = hex_to_rgb(bg)
        if fg:
            palette.glyph_rgb = hex_to_rgb(fg)
            palette.folder_glyph_rgb = hex_to_rgb(fg)
            palette.mime_glyph_rgb = hex_to_rgb(fg)
            palette.device_glyph_rgb = hex_to_rgb(fg)
        return palette

    @property
    def folder_body_hex(self) -> str:
        return rgb_to_hex(*self.folder_body_rgb)

    @property
    def folder_tab_hex(self) -> str:
        return rgb_to_hex(*self.folder_tab_rgb)

    @property
    def folder_glyph_hex(self) -> str:
        return rgb_to_hex(*self.folder_glyph_rgb)

    @property
    def mime_body_hex(self) -> str:
        return rgb_to_hex(*self.mime_body_rgb)

    @property
    def mime_fold_hex(self) -> str:
        return rgb_to_hex(*self.mime_fold_rgb)

    @property
    def mime_glyph_hex(self) -> str:
        return rgb_to_hex(*self.mime_glyph_rgb)

    @property
    def device_body_hex(self) -> str:
        return rgb_to_hex(*self.device_body_rgb)

    @property
    def device_glyph_hex(self) -> str:
        return rgb_to_hex(*self.device_glyph_rgb)

    def to_dict(self) -> dict[str, str]:
        return {
            "BASE_COLOR": rgb_to_hex(*self.base_rgb),
            "CONTAINER_COLOR": self.container_hex,
            "GLYPH_COLOR": self.glyph_hex,
            "FOLDER_BODY": self.folder_body_hex,
            "FOLDER_TAB": self.folder_tab_hex,
            "FOLDER_GLYPH": self.folder_glyph_hex,
            "MIME_BODY": self.mime_body_hex,
            "MIME_FOLD": self.mime_fold_hex,
            "MIME_GLYPH": self.mime_glyph_hex,
            "DEVICE_BODY": self.device_body_hex,
            "DEVICE_GLYPH": self.device_glyph_hex,
        }


def get_current_palette(
    custom_hex: str | None = None,
    dark_mode: bool | None = None,
    use_overrides: bool = True,
) -> MaterialPalette:
    """
    Generate a palette from a custom hex color or the active GNOME wallpaper.

    User-pinned foreground/background colours (set with
    ``pixel-monochrome --fg/--bg``) are layered on top, so manual colours survive
    wallpaper changes.  Pass ``use_overrides=False`` to ignore them.

    ``dark_mode`` defaults to GNOME's current color scheme (overridable with the
    ``PIXEL_MONOCHROME_SCHEME=light|dark`` environment variable).
    """
    if dark_mode is None:
        dark_mode = _resolve_dark_mode()

    fg = bg = None
    if use_overrides:
        try:
            from pixel_monochrome.shapes import get_color_overrides

            fg, bg = get_color_overrides()
        except Exception:
            fg = bg = None

    if custom_hex:
        palette = MaterialPalette(hex_to_rgb(custom_hex), dark_mode=dark_mode)
    else:
        wall_path = get_gnome_wallpaper_path()
        if wall_path and os.path.exists(wall_path):
            from pixel_monochrome.shapes import get_color_preferences
            choices = extract_wallpaper_colors(wall_path)
            index = get_color_preferences()["wallpaper_color"]
            rgb = choices[index] if index < len(choices) else choices[0]
        else:
            rgb = DEFAULT_ACCENT_RGB
        palette = MaterialPalette(rgb, dark_mode=dark_mode)

    if (fg or bg) and not custom_hex:
        palette = palette.with_overrides(foreground=fg, background=bg)

    return palette

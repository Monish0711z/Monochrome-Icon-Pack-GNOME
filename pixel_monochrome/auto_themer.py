# SPDX-License-Identifier: GPL-3.0-only
"""
Pixel Monochrome Dynamic Auto-Themer.
Identifies any newly downloaded or installed application, extracts its official logo,
and completely transforms its colors into the active Material You monochrome palette
inside the Google Pixel circular container.
"""

import base64
import configparser
import glob
import io
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
from pixel_monochrome.raster_colors import recolor_embedded_rasters

# Import existing theme builder components
from pixel_monochrome.extractor import MaterialPalette, get_current_palette
from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS, APP_ALIASES
from pixel_monochrome.shapes import (
    get_app_template,
    get_active_shape,
    get_container_svg,
    normalize_shape,
)
from pixel_monochrome.theme_builder import (
    DEFAULT_THEME_DIR,
    apply_palette,
    update_icon_cache,
    notify_gnome_shell,
)

DESKTOP_DIRS = [
    Path.home() / ".local" / "share" / "applications",
    Path.home() / ".local" / "share" / "flatpak" / "exports" / "share" / "applications",
    Path("/var/lib/flatpak/exports/share/applications"),
    Path("/usr/local/share/applications"),
    Path("/usr/share/applications"),
]

ICON_SEARCH_DIRS = [
    Path.home() / ".local" / "share" / "icons" / "hicolor",
    Path.home() / ".local" / "share" / "flatpak" / "exports" / "share" / "icons" / "hicolor",
    Path("/var/lib/flatpak/exports/share/icons/hicolor"),
    Path("/usr/share/icons/hicolor"),
    Path.home() / ".local" / "share" / "pixmaps",
    Path("/usr/share/pixmaps"),
    Path("/usr/share/icons/Papirus"),
    Path("/usr/share/icons/Papirus-Dark"),
    Path("/usr/share/icons/breeze"),
    Path("/usr/share/icons/breeze-dark"),
    Path("/usr/share/icons/Adwaita"),
    Path("/usr/share/icons/Numix"),
    Path("/usr/share/icons/Numix-Circle"),
]


def parse_color_luminance(color_str: str) -> float | None:
    """Parse any CSS color string to perceived luminance (0.0 to 1.0)."""
    if not color_str:
        return None
    c = color_str.strip().lower()
    if c in ('none', 'transparent', 'inherit', 'currentcolor'):
        return None
    if c in ('white', '#fff', '#ffffff'):
        return 1.0
    if c in ('black', '#000', '#000000'):
        return 0.0

    # Hex 6 digits
    m6 = re.match(r'^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$', c)
    if m6:
        r, g, b = int(m6.group(1), 16), int(m6.group(2), 16), int(m6.group(3), 16)
        return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    # Hex 3 digits
    m3 = re.match(r'^#([0-9a-f])([0-9a-f])([0-9a-f])$', c)
    if m3:
        r, g, b = int(m3.group(1) * 2, 16), int(m3.group(2) * 2, 16), int(m3.group(3) * 2, 16)
        return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    # rgb(...)
    m_rgb = re.match(r'^rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', c)
    if m_rgb:
        r, g, b = int(m_rgb.group(1)), int(m_rgb.group(2)), int(m_rgb.group(3))
        return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    return 0.5


def is_cutout_color(color_str: str) -> bool:
    """Determine if a color represents a light cutout / negative space (e.g. white, light grey)."""
    lum = parse_color_luminance(color_str)
    return lum is not None and lum > 0.80


_IMAGE_EXTENSIONS = frozenset(
    {"png", "jpg", "jpeg", "webp", "gif", "bmp", "ico", "xpm", "svg"}
)


def resolve_canonical_glyph(icon_identifier: str) -> str | None:
    """
    Intelligently resolve an icon identifier or reverse-DNS desktop ID to a known curated glyph.
    Handles flatpak IDs like com.spotify.Client -> spotify, org.kde.kdenlive -> kdenlive,
    and absolute icon paths like /opt/app/.icons/spotify.png -> spotify.
    """
    if not icon_identifier:
        return None

    # 0. Icon paths (Icon=/opt/app/.icons/spotify.png) -> bare icon name.
    ident = icon_identifier.strip()
    base = os.path.basename(ident) if "/" in ident else ident
    stem, dot, ext = base.rpartition(".")
    if dot and ext.lower() in _IMAGE_EXTENSIONS:
        base = stem

    for candidate in (ident, base):
        if candidate in APP_ALIASES:
            return APP_ALIASES[candidate]
        candidate_lower = candidate.lower()
        if candidate_lower in APP_ALIASES:
            return APP_ALIASES[candidate_lower]
        if candidate_lower in APP_GLYPHS:
            return candidate_lower

    ident_lower = base.lower()

    # 2. Check dot-separated segments (e.g. com.spotify.Client -> 'spotify', 'client')
    segments = ident_lower.split('.')
    for seg in reversed(segments):
        if seg in APP_ALIASES:
            return APP_ALIASES[seg]
        if seg in APP_GLYPHS:
            return seg

    # 3. Check exact word tokens separated by hyphen or underscore
    tokens = re.split(r'[-_]+', ident_lower)
    for token in tokens:
        if token in APP_ALIASES:
            return APP_ALIASES[token]
        if token in APP_GLYPHS:
            return token

    return None


def find_source_icon(icon_name_or_path: str) -> Path | None:
    """Locate the source icon file for an application icon identifier."""
    if not icon_name_or_path:
        return None

    # If already an existing absolute path
    p = Path(icon_name_or_path)
    if p.is_absolute():
        if p.is_file():
            return p
        # Some AppImage integrations export a broken .svg link next to their
        # actual extensionless icon. Do not turn an absolute path into an alias.
        if p.suffix.lower().lstrip('.') in _IMAGE_EXTENSIONS and p.with_suffix('').is_file():
            return p.with_suffix('')
        return None

    # Remove potential extension if present
    base_name = re.sub(r'\.(png|svg|xpm)$', '', icon_name_or_path)

    # Subdirectories to search inside each icon theme
    subdirs = [
        "scalable/apps",
        "apps/scalable",
        "64x64/apps",
        "apps/64",
        "48x48/apps",
        "apps/48",
        "128x128/apps",
        "256x256/apps",
        "512x512/apps",
        "32x32/apps",
        "apps",
        "",
    ]

    # 1. Search for SVGs first across all search directories and subdirs
    for idir in ICON_SEARCH_DIRS:
        if not idir.exists():
            continue
        for sub in subdirs:
            folder = idir / sub if sub else idir
            candidate = folder / f"{base_name}.svg"
            if candidate.exists():
                return candidate

    # 2. Search for PNGs in descending resolution preference
    png_subdirs = [
        "512x512/apps",
        "256x256/apps",
        "128x128/apps",
        "96x96/apps",
        "64x64/apps",
        "apps/64",
        "48x48/apps",
        "apps/48",
        "32x32/apps",
        "apps",
        "",
    ]
    for idir in ICON_SEARCH_DIRS:
        if not idir.exists():
            continue
        for sub in png_subdirs:
            folder = idir / sub if sub else idir
            candidate = folder / f"{base_name}.png"
            if candidate.exists():
                return candidate

    # 3. Check /usr/share/pixmaps directly
    pixmaps = Path("/usr/share/pixmaps")
    for ext in [".svg", ".png", ".xpm"]:
        c = pixmaps / f"{base_name}{ext}"
        if c.exists():
            return c

    return None


def transform_svg_colors_to_monochrome(svg_content: str) -> str:
    """
    Exhaustively rewrite all colors in an SVG snippet so that:
      - Saturated / dark body elements become __GLYPH_COLOR__
      - Inner negative cutouts / white details become __CONTAINER_COLOR__
      - Opacity and gradations are preserved for authentic multi-layer depth.
    """
    # 1. Transform inline style attributes
    def repl_style(match):
        style = match.group(1)
        rules = [r.strip() for r in style.split(';') if r.strip()]
        new_rules = []
        for r in rules:
            if ':' not in r:
                continue
            k, v = [x.strip() for x in r.split(':', 1)]
            kl = k.lower()
            if kl == 'fill':
                if v.lower() == 'none':
                    new_rules.append('fill:none')
                elif is_cutout_color(v):
                    new_rules.append('fill:__CONTAINER_COLOR__')
                else:
                    new_rules.append('fill:__GLYPH_COLOR__')
            elif kl == 'stroke':
                if v.lower() == 'none':
                    new_rules.append('stroke:none')
                elif is_cutout_color(v):
                    new_rules.append('stroke:__CONTAINER_COLOR__')
                else:
                    new_rules.append('stroke:__GLYPH_COLOR__')
            elif kl in ('color', 'stop-color', 'flood-color'):
                if is_cutout_color(v):
                    new_rules.append(f'{kl}:__CONTAINER_COLOR__')
                else:
                    new_rules.append(f'{kl}:__GLYPH_COLOR__')
            else:
                # Preserve opacity, stroke-width, fill-rule, stroke-linecap, etc. intact
                new_rules.append(r)
        joined_rules = ";".join(new_rules)
        return f'style="{joined_rules}"'

    content = re.sub(r'style="([^"]+)"', repl_style, svg_content)

    # 2. Transform presentation attributes
    def repl_fill_attr(match):
        val = match.group(1)
        if val.lower() == 'none':
            return 'fill="none"'
        if is_cutout_color(val):
            return 'fill="__CONTAINER_COLOR__"'
        return 'fill="__GLYPH_COLOR__"'

    content = re.sub(r'fill="([^"]+)"', repl_fill_attr, content)

    def repl_stroke_attr(match):
        val = match.group(1)
        if val.lower() == 'none':
            return 'stroke="none"'
        if is_cutout_color(val):
            return 'stroke="__CONTAINER_COLOR__"'
        return 'stroke="__GLYPH_COLOR__"'

    content = re.sub(r'stroke="([^"]+)"', repl_stroke_attr, content)

    def repl_stop_color(match):
        val = match.group(1)
        if is_cutout_color(val):
            return 'stop-color="__CONTAINER_COLOR__"'
        return 'stop-color="__GLYPH_COLOR__"'

    content = re.sub(r'stop-color="([^"]+)"', repl_stop_color, content)

    # 3. String-level color sanitizer for any remaining hex or rgb colors
    def repl_hex(match):
        h = match.group(0)
        if h in ('__CONTAINER_COLOR__', '__GLYPH_COLOR__'):
            return h
        if is_cutout_color(h):
            return '__CONTAINER_COLOR__'
        return '__GLYPH_COLOR__'

    content = re.sub(r'#[0-9a-fA-F]{3,8}\b', repl_hex, content)

    def repl_rgb(match):
        rgb_str = match.group(0)
        if is_cutout_color(rgb_str):
            return '__CONTAINER_COLOR__'
        return '__GLYPH_COLOR__'

    content = re.sub(r'rgba?\([^)]+\)', repl_rgb, content)

    return content


def is_carrier_plate_element(elem, vb_w: float, vb_h: float) -> bool:
    """Identify if an SVG element acts as a full-size carrier plate / background card."""
    tag = elem.tag.split('}')[-1]
    if tag in ('defs', 'metadata', 'style', 'clipPath', 'linearGradient', 'radialGradient', 'filter'):
        return False

    if tag == 'circle':
        try:
            r = float(re.sub(r'[^\d.]', '', elem.attrib.get('r', '0')))
            cx = float(re.sub(r'[^\d.]', '', elem.attrib.get('cx', str(vb_w / 2.0))))
            cy = float(re.sub(r'[^\d.]', '', elem.attrib.get('cy', str(vb_h / 2.0))))
            if r >= 0.36 * min(vb_w, vb_h) and abs(cx - vb_w / 2.0) <= 0.15 * vb_w and abs(cy - vb_h / 2.0) <= 0.15 * vb_h:
                return True
        except Exception:
            pass

    if tag == 'rect':
        try:
            w = float(re.sub(r'[^\d.]', '', elem.attrib.get('width', '0')))
            h = float(re.sub(r'[^\d.]', '', elem.attrib.get('height', '0')))
            if w >= 0.70 * vb_w and h >= 0.70 * vb_h:
                return True
        except Exception:
            pass

    if tag == 'path':
        d = elem.attrib.get('d', '')
        # Circular arc A rx, ry
        m_arcs = re.findall(r'A\s*([\d.]+)\s*,?\s*([\d.]+)', d, re.IGNORECASE)
        for rx, ry in m_arcs:
            if float(rx) >= 0.36 * min(vb_w, vb_h) and float(ry) >= 0.36 * min(vb_w, vb_h):
                return True
        # 4-point parametric circle bezier
        if re.search(r'C\s*[\d.]+\s*,\s*[\d.]+\s+[\d.]+\s*,\s*4(?:\.0)?\s+32', d) or \
           re.search(r'C\s*[\d.]+\s*,\s*[\d.]+\s+4(?:\.0)?\s*,\s*[\d.]+\s+4', d):
            return True

    return False


def is_carrier_shadow_or_highlight(elem, vb_w: float, vb_h: float) -> bool:
    """Identify if an SVG element is a drop-shadow or top highlight of a carrier plate."""
    style = elem.attrib.get('style', '')
    op = elem.attrib.get('opacity', '')
    has_low_op = ('opacity:0.' in style or 'opacity:.' in style or op.startswith('0.') or op.startswith('.'))
    if not has_low_op:
        return False
    return is_carrier_plate_element(elem, vb_w, vb_h)


def extract_logo_from_svg(svg_path: Path) -> str | None:
    """
    Intelligently parse an SVG icon:
      - If it has an artificial carrier plate (circle/card) like OBS, Discord, Telegram, or Spotify,
        the carrier plate is stripped and the actual logo emblem is extracted, auto-centered, scaled,
        and colored in __GLYPH_COLOR__.
      - If it is an authentic shape icon without a carrier plate (like VLC traffic cone, Firefox, Obsidian),
        all parts and cutouts are preserved intact and dual-tone shaded.
    """
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()

        # Parse viewBox or width/height
        viewbox = root.attrib.get('viewBox')
        if viewbox:
            vb_parts = [float(x) for x in re.split(r'[\s,]+', viewbox.strip()) if x]
            if len(vb_parts) == 4:
                min_x, min_y, vb_w, vb_h = vb_parts
            else:
                min_x, min_y, vb_w, vb_h = 0.0, 0.0, 512.0, 512.0
        else:
            w_str = re.sub(r'[^\d.]', '', root.attrib.get('width', '512'))
            h_str = re.sub(r'[^\d.]', '', root.attrib.get('height', '512'))
            vb_w = float(w_str) if w_str else 512.0
            vb_h = float(h_str) if h_str else 512.0
            min_x, min_y = 0.0, 0.0

        if vb_w <= 0:
            vb_w = 512.0
        if vb_h <= 0:
            vb_h = 512.0

        # Recursively clean XML namespaces
        def clean_element(elem):
            if '}' in elem.tag:
                elem.tag = elem.tag.split('}', 1)[1]
            new_attrib = {}
            for k, v in elem.attrib.items():
                clean_k = k.split('}', 1)[1] if '}' in k else k
                new_attrib[clean_k] = v
            elem.attrib = new_attrib
            for child in elem:
                clean_element(child)

        clean_element(root)

        children = list(root)
        plate_indices = set()
        for i, c in enumerate(children):
            if is_carrier_plate_element(c, vb_w, vb_h) or is_carrier_shadow_or_highlight(c, vb_w, vb_h):
                plate_indices.add(i)

        remaining = [c for i, c in enumerate(children) if i not in plate_indices and c.tag not in ('defs', 'metadata', 'style')]
        had_plate = len(plate_indices) > 0 and len(remaining) > 0
        final_children = remaining if had_plate else [c for c in children if c.tag not in ('defs', 'metadata', 'style')]

        if not final_children:
            return None

        # Serialize child elements
        inner_xml_chunks = []
        for c in final_children:
            c_str = ET.tostring(c, encoding='utf-8').decode('utf-8')
            c_str = re.sub(r'<(/?)[\w-]+:', r'<\1', c_str)
            c_str = re.sub(r'xmlns(:\w+)?="[^"]*"', '', c_str)
            inner_xml_chunks.append(c_str)

        combined_children = "\n    ".join(inner_xml_chunks)

        if had_plate:
            # The carrier plate was removed. The emblem drawn on top is the primary logo!
            # Transform fills and strokes to __GLYPH_COLOR__
            combined_children = re.sub(r'fill="none"', 'fill="NONE_PLACEHOLDER"', combined_children)
            combined_children = re.sub(r'fill="[^"]+"', 'fill="__GLYPH_COLOR__"', combined_children)
            combined_children = re.sub(r'fill:[^;"]+', 'fill:__GLYPH_COLOR__', combined_children)
            combined_children = re.sub(r'NONE_PLACEHOLDER', 'none', combined_children)

            combined_children = re.sub(r'stroke="none"', 'stroke="NONE_PLACEHOLDER"', combined_children)
            combined_children = re.sub(r'stroke="[^"]+"', 'stroke="__GLYPH_COLOR__"', combined_children)
            combined_children = re.sub(r'stroke:[^;"]+', 'stroke:__GLYPH_COLOR__', combined_children)
            combined_children = re.sub(r'NONE_PLACEHOLDER', 'none', combined_children)

            # Compute precise bounding box of the remaining emblem so it is scaled to full size
            temp_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{min_x} {min_y} {vb_w} {vb_h}" width="256" height="256">
              <g fill="#000" stroke="#000">{combined_children}</g>
            </svg>'''
            try:
                # librsvg is already available on GNOME. SVG extraction must
                # not fail just because the optional CairoSVG package is absent.
                import gi
                import cairo
                gi.require_version('Rsvg', '2.0')
                from gi.repository import Rsvg
                surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 256, 256)
                viewport = Rsvg.Rectangle()
                viewport.x, viewport.y, viewport.width, viewport.height = 0, 0, 256, 256
                Rsvg.Handle.new_from_data(temp_svg.encode()).render_document(cairo.Context(surface), viewport)
                buffer = io.BytesIO()
                surface.write_to_png(buffer)
                png_bytes = buffer.getvalue()
                im = Image.open(io.BytesIO(png_bytes))
                bbox = im.split()[3].getbbox()
                if bbox:
                    bx0, by0, bx1, by1 = [coord * vb_w / 256.0 for coord in bbox]
                    bw = max(1.0, bx1 - bx0)
                    bh = max(1.0, by1 - by0)
                    target_size = 270.0
                    scale = min(target_size / bw, target_size / bh)
                    cx = bx0 + bw / 2.0
                    cy = by0 + bh / 2.0
                else:
                    scale = min(270.0 / vb_w, 270.0 / vb_h)
                    cx = min_x + vb_w / 2.0
                    cy = min_y + vb_h / 2.0
            except Exception:
                scale = min(270.0 / vb_w, 270.0 / vb_h)
                cx = min_x + vb_w / 2.0
                cy = min_y + vb_h / 2.0
        else:
            # Genuine shape-based icon (VLC cone, Firefox, Obsidian)
            combined_children = transform_svg_colors_to_monochrome(combined_children)
            target_size = 270.0
            scale = min(target_size / vb_w, target_size / vb_h)
            cx = min_x + vb_w / 2.0
            cy = min_y + vb_h / 2.0

        glyph_svg = f"""
        <!-- Auto-extracted & color-transformed vector logo -->
        <g transform="translate(256, 256) scale({scale:.4f}) translate({-cx:.2f}, {-cy:.2f})" fill="__GLYPH_COLOR__" stroke="__GLYPH_COLOR__">
          {combined_children}
        </g>
        """
        return glyph_svg
    except Exception as e:
        print(f"Notice: SVG extraction error for {svg_path}: {e}")
        return None


def extract_logo_from_image(img_path: Path, palette: MaterialPalette | None = None) -> str | None:
    """
    Extract and recolor raster images (PNG) into the Material You monochrome palette
    using smooth duotone luminance interpolation inside the Google Pixel circular container.
    """
    try:
        palette = palette or get_current_palette()
        im = Image.open(img_path).convert('RGBA')

        # Crop to visible non-transparent content (alpha > 20)
        alpha = im.split()[3]
        mask = alpha.point(lambda p: 255 if p > 20 else 0)
        bbox = mask.getbbox()
        if not bbox:
            return None

        im = im.crop(bbox)
        w, h = im.size

        glyph_r, glyph_g, glyph_b = palette.glyph_rgb
        cont_r, cont_g, cont_b = palette.container_rgb

        recolored = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        for y in range(h):
            for x in range(w):
                r, g, b, a = im.getpixel((x, y))
                if a > 20:
                    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                    nr = int(glyph_r + (cont_r - glyph_r) * lum)
                    ng = int(glyph_g + (cont_g - glyph_g) * lum)
                    nb = int(glyph_b + (cont_b - glyph_b) * lum)
                    recolored.putpixel((x, y), (nr, ng, nb, a))

        target_size = 270.0
        scale = min(target_size / max(1, w), target_size / max(1, h))
        nw = max(1, int(w * scale))
        nh = max(1, int(h * scale))
        resized = recolored.resize((nw, nh), Image.Resampling.LANCZOS)

        canvas = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
        paste_x = 256 - nw // 2
        paste_y = 256 - nh // 2
        canvas.paste(resized, (paste_x, paste_y), resized)

        buf = io.BytesIO()
        canvas.save(buf, format='PNG')
        b64_img = base64.b64encode(buf.getvalue()).decode()

        svg_content = f"""
        <!-- Auto-recolored monochrome raster emblem -->
        <image width="512" height="512" x="0" y="0" href="data:image/png;base64,{b64_img}" />
        """
        return svg_content
    except Exception as e:
        print(f"Notice: Image extraction error for {img_path}: {e}")
        return None


def generate_monochrome_svg_for_app(
    icon_identifier: str,
    palette: MaterialPalette | None = None,
    shape: str | None = None,
    allow_fallback: bool = True,
) -> str | None:
    """
    Generate complete 512x512 Pixel Monochrome SVG for an application icon.
    Checks curated glyphs first, then attempts vector extraction with complete color transformation,
    then raster extraction with direct pixel recoloring.
    Uses the specified or active container shape.
    """
    palette = palette or get_current_palette()
    shape = normalize_shape(shape or get_active_shape())
    app_template = get_app_template(shape)

    # 1. Check curated glyphs via intelligent resolution
    canonical = resolve_canonical_glyph(icon_identifier)

    if canonical and canonical in APP_GLYPHS:
        raw_svg = app_template.format(glyph=APP_GLYPHS[canonical])
        return apply_palette(raw_svg, palette)

    # 2. Find source icon
    source_icon = find_source_icon(icon_identifier)
    if not source_icon:
        if not allow_fallback:
            return None
        # Fallback to generic app tile
        raw_svg = app_template.format(glyph=APP_GLYPHS["generic-app"])
        return apply_palette(raw_svg, palette)

    # 3. Extract and color-transform logo
    glyph = None
    if source_icon.suffix.lower() == '.svg' or b'<svg' in source_icon.read_bytes()[:4096]:
        glyph = extract_logo_from_svg(source_icon)

    if not glyph:
        glyph = extract_logo_from_image(source_icon, palette=palette)

    if not glyph:
        if not allow_fallback:
            return None
        raw_svg = app_template.format(glyph=APP_GLYPHS["generic-app"])
        return apply_palette(raw_svg, palette)

    raw_svg = app_template.format(glyph=glyph)
    return apply_palette(raw_svg, palette)


ORIGINAL_ICON_KEY = 'X-Pixel-Monochrome-Original-Icon'


def desktop_icon_identifier(desktop_path: Path) -> str:
    """Read only the main desktop entry, including a saved original icon."""
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.read(desktop_path, encoding='utf-8')
    section = parser['Desktop Entry']
    return section.get(ORIGINAL_ICON_KEY) or section.get('Icon', '')


def preserve_original_icon(app_id: str, source_icon: str) -> None:
    """Keep a full-color hicolor fallback for the stable desktop icon name.

    AppImage mount paths can vanish when an app exits. This also preserves the
    normal app logo if the user switches to a different desktop icon theme.
    """
    source = find_source_icon(source_icon)
    if source is None:
        return
    data = source.read_bytes()
    base = Path.home() / '.local/share/icons/hicolor'
    if b'<svg' in data[:4096]:
        destination = base / 'scalable/apps' / f'{app_id}.svg'
    else:
        destination = base / '256x256/apps' / f'{app_id}.png'
        with Image.open(io.BytesIO(data)) as image:
            buffer = io.BytesIO()
            image.convert('RGBA').save(buffer, format='PNG')
            data = buffer.getvalue()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists() or destination.read_bytes() != data:
        destination.write_bytes(data)


def use_themed_desktop_icon(desktop_path: Path, app_id: str, source_icon: str) -> None:
    """Override absolute Icon paths in a user-local copy; preserve all commands.

    GNOME bypasses the icon theme for absolute paths. Save that original path
    for future re-extraction while pointing just the main Icon key at the theme.
    """
    if not Path(source_icon).is_absolute():
        return
    preserve_original_icon(app_id, source_icon)
    directory = Path.home() / '.local/share/applications'
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / desktop_path.name
    lines = desktop_path.read_text(encoding='utf-8').splitlines(keepends=True)
    output, main, replaced, saved = [], False, False, False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('['):
            if main and not saved:
                output.append(f'{ORIGINAL_ICON_KEY}={source_icon}\n')
                saved = True
            main = stripped == '[Desktop Entry]'
        if main and stripped.startswith('Icon='):
            output.append(f'Icon={app_id}\n')
            replaced = True
        else:
            output.append(line if line.endswith('\n') else line + '\n')
        if main and stripped.startswith(ORIGINAL_ICON_KEY + '='):
            saved = True
    if not replaced:
        raise ValueError('Desktop entry has no main Icon key')
    if main and not saved:
        output.append(f'{ORIGINAL_ICON_KEY}={source_icon}\n')
    text = ''.join(output)
    if destination != desktop_path and destination.exists():
        # Never overwrite a higher-priority user launcher with its vendor copy.
        return
    if destination.exists() and destination.read_text(encoding='utf-8') == text:
        return
    temporary = destination.with_suffix('.desktop.pixel-monochrome-tmp')
    temporary.write_text(text, encoding='utf-8')
    temporary.replace(destination)


def needs_auto_theme(desktop_path: Path, theme_dir: Path) -> bool:
    """Retry missing/placeholder icons and absolute paths that bypass the theme."""
    target = theme_dir / 'scalable/apps' / f'{desktop_path.stem}.svg'
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        parser.read(desktop_path, encoding='utf-8')
        entry = parser['Desktop Entry']
        icon = entry.get(ORIGINAL_ICON_KEY) or entry.get('Icon', '')
        if not icon or icon.endswith('-symbolic') or desktop_path.name.endswith('-panel.desktop'):
            return False
        complete = target.exists() and 'Generic App:' not in target.read_text(encoding='utf-8')
        if complete and not Path(entry.get('Icon', '')).is_absolute():
            return False
        return bool(resolve_canonical_glyph(icon) or find_source_icon(icon)
                    or (entry.get(ORIGINAL_ICON_KEY) and find_source_icon(desktop_path.stem)))
    except (OSError, KeyError, configparser.Error):
        return False


def auto_theme_desktop_file(
    desktop_path: str | Path,
    theme_dir: Path = DEFAULT_THEME_DIR,
    palette: MaterialPalette | None = None,
    shape: str | None = None,
) -> bool:
    """
    Process a single desktop file: extract its icon identifier, synthesize its monochrome icon,
    and create all required symlinks in scalable/apps.
    """
    desktop_path = Path(desktop_path)
    if not desktop_path.exists():
        return False

    # Parse desktop file
    icon_name = None
    exec_cmd = None
    app_id = desktop_path.stem

    try:
        icon_name = desktop_icon_identifier(desktop_path)
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        parser.read(desktop_path, encoding='utf-8')
        command = shlex.split(parser['Desktop Entry'].get('Exec', ''))
        if command:
            exec_cmd = os.path.basename(command[0])
    except Exception as e:
        print(f"Notice: Failed to read desktop file {desktop_path}: {e}")
        return False

    if not icon_name:
        icon_name = app_id

    # Do not create circular app containers for symbolic icons or settings panels
    if icon_name.endswith('-symbolic') or desktop_path.name.endswith('-panel.desktop'):
        return False

    palette = palette or get_current_palette()
    apps_target = theme_dir / "scalable" / "apps"
    apps_target.mkdir(parents=True, exist_ok=True)

    # Target SVG path
    primary_svg = apps_target / f"{app_id}.svg"
    source_identifier = icon_name
    if not resolve_canonical_glyph(icon_name) and not find_source_icon(icon_name):
        # A previously cached original can outlive a temporary AppImage mount.
        cached = find_source_icon(app_id)
        if cached:
            source_identifier = str(cached)
    svg_code = generate_monochrome_svg_for_app(source_identifier, palette, shape=shape, allow_fallback=False)
    if not svg_code:
        return False

    if primary_svg.is_symlink() or primary_svg.exists():
        try:
            primary_svg.unlink()
        except Exception:
            pass

    with open(primary_svg, 'w', encoding='utf-8') as f:
        f.write(svg_code)

    # Create aliases/symlinks for icon_name and exec_cmd
    aliases = {app_id, icon_name}
    if exec_cmd:
        aliases.add(exec_cmd)
    if '.' in app_id:
        short = app_id.split('.')[-1]
        aliases.add(short)
        aliases.add(short.lower())

    for alias in aliases:
        if (not alias or alias == app_id or not re.fullmatch(r'[A-Za-z0-9_.+-]+', alias)
                or alias in ('.', '..', 'env', 'flatpak', 'sh', 'bash', 'python', 'python3',
                             'gio', 'xdg-open', 'true')):
            continue
        # Protect curated glyphs and aliases from being hijacked by secondary apps/web-apps
        if alias in APP_GLYPHS or alias in APP_ALIASES:
            continue
        link = apps_target / f"{alias}.svg"
        if link.is_symlink() or link.exists():
            # If already pointing to a curated SVG, preserve it
            if link.is_symlink():
                target_name = os.path.basename(os.readlink(link))
                if target_name.endswith('.svg') and target_name[:-4] in APP_GLYPHS:
                    continue
            try:
                link.unlink()
            except Exception:
                pass
        try:
            link.symlink_to(f"{app_id}.svg")
        except Exception:
            pass

    use_themed_desktop_icon(desktop_path, app_id, icon_name)
    return True


def auto_theme_system(
    theme_dir: Path = DEFAULT_THEME_DIR,
    palette: MaterialPalette | None = None,
    force: bool = False,
    shape: str | None = None,
    changed_desktops: list[Path] | None = None,
) -> int:
    """
    Scan all installed applications across system, flatpak, and user directories.
    Automatically generates monochrome icons for any unthemed application.
    Uses the specified or active container shape.
    """
    palette = palette or get_current_palette()
    shape = normalize_shape(shape or get_active_shape(theme_dir.name))
    apps_target = theme_dir / "scalable" / "apps"
    apps_target.mkdir(parents=True, exist_ok=True)

    # Ensure no symbolic icons are ever kept in scalable/apps (protects GNOME Settings)
    for sym_svg in apps_target.glob("*-symbolic.svg"):
        try:
            sym_svg.unlink()
        except Exception:
            pass

    themed_count = 0
    desktop_files = []

    for ddir in DESKTOP_DIRS:
        if ddir.exists():
            for f in ddir.glob("*.desktop"):
                if not f.name.endswith("-panel.desktop"):
                    desktop_files.append(f)

    print(f"[Auto-Themer] Found {len(desktop_files)} desktop entries across system paths.")

    seen = set()
    for df in desktop_files:
        if df.name in seen:
            continue
        seen.add(df.name)
        app_id = df.stem
        target_icon = apps_target / f"{app_id}.svg"

        if not force and not needs_auto_theme(df, theme_dir):
            continue

        try:
            success = auto_theme_desktop_file(df, theme_dir, palette, shape=shape)
            if success:
                themed_count += 1
                if changed_desktops is not None:
                    changed_desktops.append(df)
        except Exception as e:
            print(f"[Auto-Themer] Error theming {df.name}: {e}")

    if themed_count > 0 or force:
        print(f"[Auto-Themer] Themed {themed_count} applications with full color transformation. Updating icon cache...")
        update_icon_cache(theme_dir)
    else:
        print("[Auto-Themer] All applications are already themed.")

    return themed_count


# ---------------------------------------------------------------------------
# Keeping every installed shape variant in sync
# ---------------------------------------------------------------------------


def installed_variant_dirs() -> list[Path]:
    """All installed Pixel Monochrome shape variants (excluding cache twins)."""
    from pixel_monochrome.release_install import read_state
    from pixel_monochrome.shapes import SUPPORTED_SHAPES
    icons_dir = Path.home() / ".local" / "share" / "icons"
    known = ['Pixel-Monochrome'] + [
        'Pixel-Monochrome-' + '-'.join(part.capitalize() for part in key.split('-'))
        for key in SUPPORTED_SHAPES]
    names = read_state().get('icon_themes', known)
    return [icons_dir / name for name in names
            if name in known and (icons_dir / name).is_dir()]


def auto_theme_desktop_file_everywhere(
    desktop_path: str | Path,
    palette: MaterialPalette | None = None,
    skip_existing: bool = True,
) -> int:
    """Theme one app into *every* installed shape variant, each in its own shape.

    Without this, a newly installed app only lands in whichever variant happens
    to be selected, so switching to another shape later loses its icon.
    """
    palette = palette or get_current_palette()
    app_id = Path(desktop_path).stem
    themed = 0
    for variant in installed_variant_dirs():
        target = variant / "scalable" / "apps" / f"{app_id}.svg"
        if skip_existing and not needs_auto_theme(Path(desktop_path), variant):
            continue
        try:
            shape = get_active_shape(variant.name)
            if auto_theme_desktop_file(desktop_path, variant, palette, shape=shape):
                update_icon_cache(variant)
                themed += 1
        except Exception as e:
            print(f"[Auto-Themer] {variant.name}: {e}")
    return themed


def retemplate_app_icon(
    svg_text: str,
    shape: str,
    palette: MaterialPalette,
    source_palette: dict[str, str] | None = None,
) -> str:
    """Rewrite an auto-generated icon for another container shape/palette.

    The glyph artwork is shape-independent, so only the container element and
    the palette colours need replacing.  This avoids re-extracting every source
    icon (hundreds of raster analyses) when syncing variants.
    """
    shape = normalize_shape(shape)
    if source_palette:
        old_container = source_palette.get("container")
        old_glyph = source_palette.get("glyph")
        svg_text = recolor_embedded_rasters(svg_text, old_container, old_glyph, palette)
        if old_container:
            svg_text = svg_text.replace(old_container, palette.container_hex)
        if old_glyph:
            svg_text = svg_text.replace(old_glyph, palette.glyph_hex)

    container = get_container_svg(shape, fill=palette.container_hex)
    pattern = re.compile(
        r"  <!-- Material You Container \([^)]*\) -->\n  .*?\n",
        re.S,
    )
    replaced, count = pattern.subn(
        f"  <!-- Material You Container ({shape}) -->\n  {container}\n",
        svg_text,
        count=1,
    )
    return apply_palette(replaced if count else svg_text, palette)


def sync_variants_from(source_dir: Path, palette: MaterialPalette | None = None) -> int:
    """Fill in missing auto-themed icons in every other variant.

    Copies the runtime-generated app icons from *source_dir* into all installed
    variants, re-templating each one to that variant's own container shape.
    """
    palette = palette or get_current_palette()
    apps_dir = source_dir / "scalable" / "apps"
    if not apps_dir.is_dir():
        return 0

    source_palette = None
    try:
        state = json.loads((source_dir / ".auto-state.json").read_text(encoding="utf-8"))
        source_palette = state.get("palette")
    except Exception:
        source_palette = None

    icons: dict[str, str] = {}
    links: dict[str, str] = {}
    for f in apps_dir.glob("*.svg"):
        try:
            if f.is_symlink():
                links[f.name] = os.readlink(f)
            else:
                icons[f.name] = f.read_text(encoding="utf-8")
        except Exception:
            pass

    added = 0
    for variant in installed_variant_dirs():
        if variant.resolve() == Path(source_dir).resolve():
            continue
        target_apps = variant / "scalable" / "apps"
        target_apps.mkdir(parents=True, exist_ok=True)
        shape = get_active_shape(variant.name)
        changed = False
        for name, text in icons.items():
            dest = target_apps / name
            if dest.exists() or dest.is_symlink():
                continue
            try:
                dest.write_text(
                    retemplate_app_icon(text, shape, palette, source_palette),
                    encoding="utf-8",
                )
                added += 1
                changed = True
            except Exception:
                pass
        for name, target in links.items():
            dest = target_apps / name
            if dest.exists() or dest.is_symlink():
                continue
            try:
                dest.symlink_to(target)
                added += 1
                changed = True
            except Exception:
                pass
        if changed:
            update_icon_cache(variant)
    print(f"[Auto-Themer] Synced {added} icons across shape variants.")
    return added

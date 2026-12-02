# SPDX-License-Identifier: GPL-3.0-only
"""Render a reproducible public showcase, with no user wallpaper or preferences."""
import io
from pathlib import Path
import subprocess
import gi
import cairo
from PIL import Image, ImageDraw, ImageFont

gi.require_version('Rsvg', '2.0')
from gi.repository import Rsvg
from pixel_monochrome.extractor import MaterialPalette
from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS
from pixel_monochrome.shapes import get_app_template
from pixel_monochrome.theme_builder import apply_palette


def raster(svg, size):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    viewport = Rsvg.Rectangle()
    viewport.x, viewport.y, viewport.width, viewport.height = 0, 0, size, size
    Rsvg.Handle.new_from_data(svg.encode()).render_document(cairo.Context(surface), viewport)
    buffer = io.BytesIO()
    surface.write_to_png(buffer)
    buffer.seek(0)
    return Image.open(buffer).convert('RGBA')


def render_preview(output):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    def font(size):
        try:
            path = subprocess.run(['fc-match', '-f', '%{file}', 'sans'], capture_output=True, text=True, check=True).stdout
            return ImageFont.truetype(path, size)
        except (OSError, subprocess.CalledProcessError):
            return ImageFont.load_default()
    canvas = Image.new('RGB', (1280, 730), '#17171c')
    draw = ImageDraw.Draw(canvas)
    draw.text((58, 40), 'Monochrome Icon Pack GNOME', font=font(42), fill='#f0edf5')
    draw.text((58, 102), 'Wallpaper-inspired icons. Your shape. Your colors.', font=font(21), fill='#bcb5c6')
    apps = [('nautilus', 'Files'), ('software', 'Software'), ('terminal', 'Terminal'),
            ('text-editor', 'Editor'), ('disks', 'Disks'), ('firewall', 'Firewall'),
            ('calculator', 'Calculator'), ('customize-icons', 'Customize')]
    for row, (dark, label, rgb) in enumerate(((False, 'Light / wallpaper colors', (56, 130, 98)),
                                             (True, 'Dark / subtle wallpaper tint + dynamic foreground', (89, 104, 181)))):
        y = 203 + row * 247
        draw.text((58, y - 38), label, font=font(19), fill='#bcb5c6')
        palette = MaterialPalette(rgb, dark_mode=dark)
        for col, (name, title) in enumerate(apps):
            x = 50 + col * 149
            svg = apply_palette(get_app_template('pebble').format(glyph=APP_GLYPHS[name]), palette)
            icon = raster(svg, 126)
            canvas.paste(icon, (x, y), icon)
            draw.text((x + 63, y + 142), title, anchor='mt', font=font(16), fill='#ddd7e4')
    draw.text((58, 677), 'GNOME desktop · automatic app theming · native color customizer', font=font(18), fill='#9991a5')
    canvas.save(output)
    return output.resolve()

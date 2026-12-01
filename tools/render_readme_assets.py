# SPDX-License-Identifier: GPL-3.0-only
"""Rebuild the README galleries using project glyphs and fixed sample palettes."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw, ImageFont
from pixel_monochrome.preview import raster, render_preview
from pixel_monochrome.extractor import MaterialPalette
from pixel_monochrome.glyphs.apps_glyphs import APP_GLYPHS
from pixel_monochrome.shapes import get_app_template
from pixel_monochrome.theme_builder import apply_palette

ROOT = Path(__file__).resolve().parents[1]


def font(size):
    path = subprocess.run(['fc-match', '-f', '%{file}', 'sans'],
                          capture_output=True, text=True, check=True).stdout
    return ImageFont.truetype(path, size)


def render_shapes(output):
    canvas = Image.new('RGB', (1440, 880), '#17171c')
    draw = ImageDraw.Draw(canvas)
    draw.text((56, 36), 'Seven shapes. One monochrome language.',
              font=font(38), fill='#f0edf5')
    draw.text((56, 94), 'The same Files glyph, in light and dark sample palettes.',
              font=font(20), fill='#bcb5c6')
    shapes = [('circle', 'Circle'), ('squircle', 'Squircle'),
              ('rounded-square', 'Rounded square'), ('teardrop', 'Teardrop'),
              ('hexagon', 'Hexagon'), ('pebble', 'Pebble · default'),
              ('square', 'Square')]
    for index, (shape, label) in enumerate(shapes):
        row, col = divmod(index, 4)
        x, y = 48 + col * 340, 158 + row * 338
        draw.rounded_rectangle((x, y, x + 320, y + 308), radius=28, fill='#222128')
        draw.text((x + 22, y + 22), label, font=font(22), fill='#f0edf5')
        for dark, offset in [(False, 12), (True, 162)]:
            palette = MaterialPalette((89, 104, 181), dark_mode=dark)
            svg = apply_palette(get_app_template(shape).format(glyph=APP_GLYPHS['nautilus']), palette)
            icon = raster(svg, 148)
            canvas.paste(icon, (x + offset, y + 82), icon)
            draw.text((x + offset + 74, y + 250), 'Dark' if dark else 'Light',
                      anchor='mt', font=font(17), fill='#bcb5c6')
    x, y = 1068, 496
    draw.text((x + 14, y + 60), 'Make it yours.', font=font(30), fill='#f0edf5')
    draw.text((x + 14, y + 116), 'Wallpaper colors\nCustom foreground + background\nFollow system appearance',
              font=font(17), fill='#bcb5c6', spacing=15)
    draw.text((56, 837), 'MONOCHROME ICON PACK GNOME', font=font(17), fill='#9991a5')
    canvas.save(output)


if __name__ == '__main__':
    render_preview(ROOT / 'assets/showcase.png')
    render_shapes(ROOT / 'assets/shapes.png')

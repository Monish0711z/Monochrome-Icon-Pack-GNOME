# SPDX-License-Identifier: GPL-3.0-only
"""Recolor embedded duotone logos when a generated icon palette changes."""
import base64
import io
import re
from PIL import Image


def recolor_embedded_rasters(svg, old_container, old_glyph, palette):
    if not old_container or not old_glyph:
        return svg
    def rgb(value):
        value = value.lstrip('#')
        return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))
    start, end = rgb(old_glyph), rgb(old_container)
    if start == palette.glyph_rgb and end == palette.container_rgb:
        return svg
    delta = tuple(b-a for a, b in zip(start, end))
    magnitude = sum(d*d for d in delta)
    def replace(match):
        with Image.open(io.BytesIO(base64.b64decode(match.group(2)))) as source:
            image = source.convert('RGBA')
        pixels = bytearray(image.tobytes())
        for i in range(0, len(pixels), 4):
            if not pixels[i+3]:
                continue
            t = sum((pixels[i+c] - start[c]) * delta[c] for c in range(3)) / magnitude if magnitude else 0
            t = max(0, min(1, t))
            for c in range(3):
                pixels[i+c] = round(palette.glyph_rgb[c] + t * (palette.container_rgb[c]-palette.glyph_rgb[c]))
        image = Image.frombytes('RGBA', image.size, bytes(pixels))
        output = io.BytesIO()
        image.save(output, format='PNG')
        return match.group(1) + base64.b64encode(output.getvalue()).decode() + match.group(3)
    return re.sub(r'((?:href|xlink:href)="data:image/png;base64,)([A-Za-z0-9+/=]+)(")', replace, svg)

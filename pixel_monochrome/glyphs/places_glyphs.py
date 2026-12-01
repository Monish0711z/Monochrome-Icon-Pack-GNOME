# SPDX-License-Identifier: GPL-3.0-only
"""
Material You Folder and Places Glyphs for GNOME.
Canvas: 512x512.
Clean rounded folder geometry with customizable tab, body, and emblem tones.
"""

# Base folder SVG template. Emblem SVG snippet will be placed at {emblem}.
FOLDER_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%">
  <!-- Folder Back Tab -->
  <path d="M 56 128 C 56 102 76 82 102 82 H 196 C 214 82 230 94 240 110 L 264 148 H 410 C 436 148 456 168 456 194 V 416 C 456 442 436 462 410 462 H 102 C 76 462 56 442 56 416 Z" fill="__FOLDER_TAB__" />
  <!-- Folder Front Body -->
  <rect x="48" y="164" width="416" height="284" rx="34" fill="__FOLDER_BODY__" />
  <!-- Inner Emblem -->
  {emblem}
</svg>"""

# Standalone Trash Template (Real waste bin, not a folder)
TRASH_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%">
  <!-- Material You Circle Container (matching apps/places) -->
  <circle cx="256" cy="256" r="216" fill="__CONTAINER_COLOR__" />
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
    {extra}
  </g>
</svg>"""

TRASH_FULL_EXTRA = """
    <!-- Trash Full Paper / Waste Indicator -->
    <path d="M 215 150 L 256 120 L 297 150" stroke-width="22" stroke-linecap="round" />
"""

PLACES_EMBLEMS: dict[str, str] = {
    # Generic folder: clean interior, no weird minus sign
    "folder": "",

    "user-home": """
        <!-- Home: Rounded roof house with door -->
        <path d="M 256 218 L 190 272 V 368 C 190 376 196 382 204 382 H 236 V 320 H 276 V 382 H 308 C 316 382 322 376 322 368 V 272 Z" fill="__FOLDER_GLYPH__" />
    """,

    "user-desktop": """
        <!-- Desktop: Display screen and stand -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <rect x="186" y="226" width="140" height="96" rx="16" stroke-width="22" />
          <line x1="256" y1="322" x2="256" y2="360" stroke-width="22" />
          <line x1="216" y1="360" x2="296" y2="360" stroke-width="22" />
        </g>
    """,

    "user-documents": """
        <!-- Documents: Sheet with text lines -->
        <g stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <path d="M 200 220 H 274 L 312 258 V 372 C 312 380 306 386 298 386 H 200 C 192 386 186 380 186 372 V 234 C 186 226 192 220 200 220 Z" fill="none" stroke-width="20" />
          <path d="M 274 220 V 258 H 312" fill="none" stroke-width="18" />
          <line x1="216" y1="292" x2="282" y2="292" stroke-width="18" />
          <line x1="216" y1="332" x2="265" y2="332" stroke-width="18" />
        </g>
    """,

    "user-downloads": """
        <!-- Downloads: Down arrow into tray -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <line x1="256" y1="218" x2="256" y2="322" stroke-width="24" />
          <polyline points="222 288 256 322 290 288" stroke-width="24" />
          <path d="M 194 336 V 368 C 194 376 200 382 208 382 H 304 C 312 382 318 376 318 368 V 336" stroke-width="22" />
        </g>
    """,

    "user-music": """
        <!-- Music: Beamed eighth notes -->
        <g fill="__FOLDER_GLYPH__" stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="224" cy="355" r="22" stroke="none" />
          <circle cx="288" cy="330" r="22" stroke="none" />
          <polyline points="246 355 246 230 310 210 310 330" fill="none" stroke-width="20" />
          <line x1="246" y1="262" x2="310" y2="242" stroke-width="16" />
        </g>
    """,

    "user-pictures": """
        <!-- Pictures: Landscape photo frame with mountains and sun -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <rect x="186" y="226" width="140" height="112" rx="20" stroke-width="22" />
          <circle cx="224" cy="260" r="12" fill="__FOLDER_GLYPH__" stroke="none" />
          <path d="M 196 324 L 232 282 L 260 312 L 285 272 L 316 324" stroke-width="18" />
        </g>
    """,

    "user-videos": """
        <!-- Videos: Film play button in rounded frame -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <rect x="184" y="226" width="144" height="112" rx="22" stroke-width="22" />
          <polygon points="242 256 284 282 242 308" fill="__FOLDER_GLYPH__" stroke="__FOLDER_GLYPH__" stroke-width="8" />
        </g>
    """,

    "folder-publicshare": """
        <!-- Public: Network share broadcast / person -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round">
          <circle cx="256" cy="256" r="28" stroke-width="22" />
          <path d="M 205 352 C 205 316 228 300 256 300 C 284 300 307 316 307 352" stroke-width="22" />
        </g>
    """,

    "folder-templates": """
        <!-- Templates: Layout ruler -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <rect x="190" y="230" width="132" height="110" rx="18" stroke-width="22" />
          <line x1="190" y1="266" x2="230" y2="266" stroke-width="18" />
          <line x1="190" y1="302" x2="245" y2="302" stroke-width="18" />
        </g>
    """,

    "folder-recent": """
        <!-- Recent: Clock face with hands at 10:10 -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="256" cy="286" r="54" stroke-width="22" />
          <polyline points="256 250 256 286 284 300" stroke-width="20" />
        </g>
    """,

    "folder-saved-search": """
        <!-- Saved search: Magnifying glass -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round">
          <circle cx="242" cy="272" r="38" stroke-width="22" />
          <line x1="272" y1="302" x2="316" y2="346" stroke-width="24" />
        </g>
    """,

    "folder-remote": """
        <!-- Remote: Cloud globe network -->
        <g fill="none" stroke="__FOLDER_GLYPH__" stroke-linecap="round">
          <circle cx="256" cy="286" r="54" stroke-width="22" />
          <line x1="202" y1="286" x2="310" y2="286" stroke-width="18" />
          <ellipse cx="256" cy="286" rx="26" ry="54" stroke-width="18" />
        </g>
    """
}

def get_trash_icons(shape: str = "circle") -> dict[str, str]:
    """Generate trash icons matching the specified container shape."""
    from pixel_monochrome.shapes import get_trash_template
    tmpl = get_trash_template(shape)
    return {
        "user-trash": tmpl.format(extra=""),
        "trash-empty": tmpl.format(extra=""),
        "user-trash-full": tmpl.format(extra=TRASH_FULL_EXTRA),
        "trash-full": tmpl.format(extra=TRASH_FULL_EXTRA),
    }

# Standalone trash icons (default circle)
TRASH_ICONS: dict[str, str] = {
    "user-trash": TRASH_TEMPLATE.format(extra=""),
    "trash-empty": TRASH_TEMPLATE.format(extra=""),
    "user-trash-full": TRASH_TEMPLATE.format(extra=TRASH_FULL_EXTRA),
    "trash-full": TRASH_TEMPLATE.format(extra=TRASH_FULL_EXTRA),
}

PLACES_ALIASES: dict[str, str] = {
    "folder-home": "user-home",
    "user-home": "user-home",
    "folder-desktop": "user-desktop",
    "user-desktop": "user-desktop",
    "folder-documents": "user-documents",
    "user-documents": "user-documents",
    "folder-download": "user-downloads",
    "folder-downloads": "user-downloads",
    "user-download": "user-downloads",
    "user-downloads": "user-downloads",
    "folder-music": "user-music",
    "user-music": "user-music",
    "folder-pictures": "user-pictures",
    "folder-photos": "user-pictures",
    "user-pictures": "user-pictures",
    "user-photos": "user-pictures",
    "folder-videos": "user-videos",
    "folder-movies": "user-videos",
    "user-videos": "user-videos",
    "user-movies": "user-videos",
    "trash-empty": "trash-empty",
    "user-trash": "user-trash",
    "trash-full": "trash-full",
    "user-trash-full": "user-trash-full",
    "folder-public": "folder-publicshare",
    "folder-publicshare": "folder-publicshare",
    "folder-templates": "folder-templates",
    "folder-recent": "folder-recent",
    "folder-saved-search": "folder-saved-search",
    "folder-network": "folder-remote",
    "folder-remote": "folder-remote",
    "inode-directory": "folder",
}

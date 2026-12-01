# SPDX-License-Identifier: GPL-3.0-only
"""
Material You Mimetype Glyphs for GNOME.
Canvas: 512x512.
Clean document sheet with rounded corners, folded corner, and inner type emblem.
"""

MIME_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%">
  <!-- Document Sheet -->
  <path d="M136 72 H296 L376 152 V416 C376 430 364 440 350 440 H162 C148 440 136 430 136 416 Z" fill="__MIME_BODY__" stroke="__MIME_FOLD__" stroke-width="8" stroke-linejoin="round" />
  <!-- Folded Corner -->
  <path d="M296 72 V132 C296 142 306 152 316 152 H376 Z" fill="__MIME_FOLD__" />
  <!-- Inner Emblem -->
  <g transform="translate(0, 30)" fill="__MIME_GLYPH__" stroke="__MIME_GLYPH__">
    {emblem}
  </g>
</svg>"""

MIME_EMBLEMS: dict[str, str] = {
    "text-plain": """
        <!-- Text lines -->
        <line x1="190" y1="200" x2="322" y2="200" stroke-width="20" stroke-linecap="round" />
        <line x1="190" y1="245" x2="322" y2="245" stroke-width="20" stroke-linecap="round" />
        <line x1="190" y1="290" x2="322" y2="290" stroke-width="20" stroke-linecap="round" />
        <line x1="190" y1="335" x2="260" y2="335" stroke-width="20" stroke-linecap="round" />
    """,

    "text-x-script": """
        <!-- Code: < / > -->
        <path d="M210 220 L175 255 L210 290" fill="none" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M302 220 L337 255 L302 290" fill="none" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" />
        <line x1="270" y1="205" x2="242" y2="305" stroke-width="20" stroke-linecap="round" />
    """,

    "application-pdf": """
        <!-- PDF emblem -->
        <rect x="180" y="215" width="152" height="96" rx="18" fill="none" stroke-width="20" stroke-linejoin="round" />
        <path d="M205 245 V285 M205 245 H220 C226 245 230 249 230 255 C230 261 226 265 220 265 H205" fill="none" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M245 245 V285 M245 245 H258 C267 245 272 253 272 265 C272 277 267 285 258 285 H245" fill="none" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M288 245 V285 M288 245 H305 M288 265 H300" fill="none" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "application-zip": """
        <!-- Zipper teeth -->
        <line x1="256" y1="165" x2="256" y2="335" stroke-width="18" stroke-linecap="round" stroke-dasharray="14 10" />
        <rect x="240" y="270" width="32" height="38" rx="8" stroke="none" />
    """,

    "audio-x-generic": """
        <!-- Audio Note -->
        <circle cx="215" cy="310" r="22" stroke="none" />
        <circle cx="285" cy="285" r="22" stroke="none" />
        <polyline points="237 310 237 205 307 185 307 285" fill="none" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "video-x-generic": """
        <!-- Video Play -->
        <rect x="180" y="205" width="152" height="110" rx="20" fill="none" stroke-width="20" stroke-linejoin="round" />
        <polygon points="240 235 285 260 240 285" stroke-width="8" stroke-linejoin="round" />
    """,

    "image-x-generic": """
        <!-- Image Frame -->
        <rect x="180" y="200" width="152" height="118" rx="18" fill="none" stroke-width="20" stroke-linejoin="round" />
        <circle cx="220" cy="235" r="14" stroke="none" />
        <path d="M190 295 L225 255 L255 285 L280 250 L320 295" fill="none" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "font-x-generic": """
        <!-- Font: Letter A -->
        <path d="M256 195 L215 305 M256 195 L297 305" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" />
        <line x1="228" y1="270" x2="284" y2="270" stroke-width="20" stroke-linecap="round" />
    """,

    "application-x-executable": """
        <!-- Executable: Gear -->
        <circle cx="256" cy="256" r="32" fill="none" stroke-width="20" />
        <path d="M256 185 V202 M256 310 V327 M185 256 H202 M310 256 H327 M206 206 L218 218 M294 294 L306 306 M206 306 L218 294 M294 218 L306 206" stroke-width="20" stroke-linecap="round" />
    """,

    "office-spreadsheet": """
        <!-- Spreadsheet Grid -->
        <rect x="180" y="200" width="152" height="120" rx="16" fill="none" stroke-width="20" stroke-linejoin="round" />
        <line x1="180" y1="240" x2="332" y2="240" stroke-width="16" />
        <line x1="180" y1="280" x2="332" y2="280" stroke-width="16" />
        <line x1="230" y1="200" x2="230" y2="320" stroke-width="16" />
        <line x1="280" y1="200" x2="280" y2="320" stroke-width="16" />
    """
}

MIME_ALIASES: dict[str, str] = {
    "text-plain": "text-plain",
    "text-x-generic": "text-plain",
    "text-markdown": "text-plain",
    "text-x-script": "text-x-script",
    "text-x-source": "text-x-script",
    "text-html": "text-x-script",
    "text-css": "text-x-script",
    "application-json": "text-x-script",
    "application-xml": "text-x-script",
    "application-javascript": "text-x-script",
    "application-pdf": "application-pdf",
    "application-zip": "application-zip",
    "application-x-tar": "application-zip",
    "application-x-7z-compressed": "application-zip",
    "application-x-rar": "application-zip",
    "package-x-generic": "application-zip",
    "audio-x-generic": "audio-x-generic",
    "video-x-generic": "video-x-generic",
    "image-x-generic": "image-x-generic",
    "font-x-generic": "font-x-generic",
    "application-x-executable": "application-x-executable",
    "application-x-sharedlib": "application-x-executable",
    "office-document": "text-plain",
    "application-msword": "text-plain",
    "application-vnd.openxmlformats-officedocument.wordprocessingml.document": "text-plain",
    "application-vnd.ms-excel": "office-spreadsheet",
    "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet": "office-spreadsheet",
    "application-vnd.ms-powerpoint": "video-x-generic",
}

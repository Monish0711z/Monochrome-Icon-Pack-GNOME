# SPDX-License-Identifier: GPL-3.0-only
"""
Material You Categories Glyphs for GNOME.
Canvas: 512x512.
"""

CATEGORY_GLYPHS_512: dict[str, str] = {
    "applications-accessories": """
        <!-- Wrench / Tool -->
        <path d="M295 160 C265 145 225 155 205 185 C195 200 195 220 205 235 L145 295 C135 305 135 320 145 330 L170 355 C180 365 195 365 205 355 L265 295 C280 305 300 305 315 295 C345 275 355 235 340 205 L310 235 L275 200 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
    """,

    "applications-development": """
        <!-- Code: < / > -->
        <path d="M205 210 L160 256 L205 302" fill="none" stroke-width="28" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M307 210 L352 256 L307 302" fill="none" stroke-width="28" stroke-linecap="round" stroke-linejoin="round" />
        <line x1="275" y1="190" x2="237" y2="322" stroke-width="26" stroke-linecap="round" />
    """,

    "applications-games": """
        <!-- Gamepad Controller -->
        <rect x="156" y="195" width="200" height="122" rx="42" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="215" y1="235" x2="215" y2="277" stroke-width="20" stroke-linecap="round" />
        <line x1="194" y1="256" x2="236" y2="256" stroke-width="20" stroke-linecap="round" />
        <circle cx="282" cy="245" r="10" stroke="none" />
        <circle cx="310" cy="267" r="10" stroke="none" />
    """,

    "applications-graphics": """
        <!-- Palette with brush -->
        <path d="M256 160 C195 160 156 200 156 256 C156 312 205 352 256 352 C275 352 285 340 285 328 C285 318 277 312 277 302 C277 290 287 280 297 280 H320 C345 280 356 260 356 235 C356 195 315 160 256 160 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <circle cx="205" cy="225" r="14" stroke="none" />
        <circle cx="256" cy="205" r="14" stroke="none" />
        <circle cx="307" cy="225" r="14" stroke="none" />
    """,

    "applications-internet": """
        <!-- Globe -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <ellipse cx="256" cy="256" rx="46" ry="100" fill="none" stroke-width="24" />
        <line x1="156" y1="256" x2="356" y2="256" stroke-width="24" />
    """,

    "applications-multimedia": """
        <!-- Play / Clapper / Music -->
        <rect x="165" y="180" width="182" height="152" rx="28" fill="none" stroke-width="26" stroke-linejoin="round" />
        <polygon points="235 225 290 256 235 287" stroke-width="10" stroke-linejoin="round" />
    """,

    "applications-office": """
        <!-- Document with chart -->
        <path d="M175 160 H285 L337 212 V332 C337 343 328 352 317 352 H175 C164 352 155 343 155 332 V180 C155 169 164 160 175 160 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="205" y1="295" x2="205" y2="265" stroke-width="20" stroke-linecap="round" />
        <line x1="235" y1="295" x2="235" y2="245" stroke-width="20" stroke-linecap="round" />
        <line x1="265" y1="295" x2="265" y2="230" stroke-width="20" stroke-linecap="round" />
    """,

    "applications-system": """
        <!-- Gear -->
        <circle cx="256" cy="256" r="42" fill="none" stroke-width="26" />
        <path d="M256 160 V185 M256 327 V352 M160 256 H185 M327 256 H352 M188 188 L206 206 M306 306 L324 324 M188 324 L206 306 M306 206 L324 188" stroke-width="26" stroke-linecap="round" />
    """,

    "applications-utilities": """
        <!-- Toolbox: lid seam, handle and latch -->
        <g fill="none" stroke="__GLYPH_COLOR__" stroke-linecap="round" stroke-linejoin="round">
          <rect x="158" y="238" width="196" height="118" rx="26" stroke-width="26" />
          <path d="M 208 238 V 206 C 208 189 222 175 239 175 H 273 C 290 175 304 189 304 206 V 238" stroke-width="24" />
          <line x1="158" y1="294" x2="354" y2="294" stroke-width="18" />
          <circle cx="256" cy="294" r="13" fill="__GLYPH_COLOR__" stroke="none" />
        </g>
    """
}

CATEGORY_ALIASES: dict[str, str] = {
    "applications-accessories": "applications-accessories",
    "applications-development": "applications-development",
    "applications-games": "applications-games",
    "applications-graphics": "applications-graphics",
    "applications-internet": "applications-internet",
    "applications-multimedia": "applications-multimedia",
    "applications-office": "applications-office",
    "applications-other": "applications-accessories",
    "applications-science": "applications-development",
    "applications-system": "applications-system",
    "applications-utilities": "applications-utilities",
    "preferences-desktop": "applications-system",
}

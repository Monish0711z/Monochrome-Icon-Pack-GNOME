# SPDX-License-Identifier: GPL-3.0-only
"""
Material You Emblems and Emotes Glyphs for GNOME.
Canvas: 512x512.
"""

EMBLEM_GLYPHS_512: dict[str, str] = {
    "emblem-favorite": """
        <!-- Star -->
        <polygon points="256 160 286 226 356 235 305 285 318 355 256 320 194 355 207 285 156 235 226 226" fill="none" stroke-width="26" stroke-linejoin="round" />
    """,

    "emblem-important": """
        <!-- Exclamation badge -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <line x1="256" y1="195" x2="256" y2="270" stroke-width="26" stroke-linecap="round" />
        <circle cx="256" cy="315" r="14" stroke="none" />
    """,

    "emblem-shared": """
        <!-- Share: 3 nodes -->
        <circle cx="210" cy="256" r="24" stroke="none" />
        <circle cx="305" cy="205" r="24" stroke="none" />
        <circle cx="305" cy="307" r="24" stroke="none" />
        <line x1="225" y1="248" x2="290" y2="213" stroke-width="20" />
        <line x1="225" y1="264" x2="290" y2="299" stroke-width="20" />
    """,

    "emblem-readonly": """
        <!-- Padlock -->
        <rect x="180" y="235" width="152" height="122" rx="24" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M210 235 V195 C210 170 230 150 256 150 C282 150 302 170 302 195 V235" fill="none" stroke-width="26" stroke-linecap="round" />
    """,

    "emblem-symbolic-link": """
        <!-- Shortcut arrow -->
        <path d="M195 315 C195 240 240 205 315 205" fill="none" stroke-width="28" stroke-linecap="round" />
        <polyline points="280 165 325 205 280 245" fill="none" stroke-width="28" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "emblem-synchronized": """
        <!-- Sync arrows -->
        <path d="M335 230 C325 190 295 165 256 165 C206 165 165 206 165 256" fill="none" stroke-width="26" stroke-linecap="round" />
        <polyline points="305 230 340 230 340 195" fill="none" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M177 282 C187 322 217 347 256 347 C306 347 347 306 347 256" fill="none" stroke-width="26" stroke-linecap="round" />
        <polyline points="207 282 172 282 172 317" fill="none" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "emblem-default": """
        <!-- Checkmark -->
        <polyline points="180 260 230 310 332 205" fill="none" stroke-width="32" stroke-linecap="round" stroke-linejoin="round" />
    """
}

EMOTE_GLYPHS_512: dict[str, str] = {
    "face-smile": """
        <!-- Smiley -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <circle cx="215" cy="225" r="14" stroke="none" />
        <circle cx="297" cy="225" r="14" stroke="none" />
        <path d="M205 275 C215 315 297 315 307 275" fill="none" stroke-width="24" stroke-linecap="round" />
    """,

    "face-sad": """
        <!-- Sad -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <circle cx="215" cy="225" r="14" stroke="none" />
        <circle cx="297" cy="225" r="14" stroke="none" />
        <path d="M205 305 C215 270 297 270 307 305" fill="none" stroke-width="24" stroke-linecap="round" />
    """,

    "face-laugh": """
        <!-- Laugh -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <path d="M195 220 L225 230 L195 240" fill="none" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M317 220 L287 230 L317 240" fill="none" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" />
        <path d="M195 265 C195 320 317 320 317 265 Z" stroke-width="12" stroke-linejoin="round" />
    """,

    "face-cool": """
        <!-- Cool sunglasses -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <rect x="185" y="215" width="55" height="35" rx="8" stroke="none" />
        <rect x="272" y="215" width="55" height="35" rx="8" stroke="none" />
        <line x1="240" y1="225" x2="272" y2="225" stroke-width="18" stroke-linecap="round" />
        <path d="M215 285 C230 305 282 305 297 285" fill="none" stroke-width="22" stroke-linecap="round" />
    """,

    "face-wink": """
        <!-- Wink -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <path d="M195 230 H235" stroke-width="24" stroke-linecap="round" />
        <circle cx="297" cy="225" r="14" stroke="none" />
        <path d="M205 275 C215 315 297 315 307 275" fill="none" stroke-width="24" stroke-linecap="round" />
    """,

    "face-surprised": """
        <!-- Surprised -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <circle cx="215" cy="220" r="14" stroke="none" />
        <circle cx="297" cy="220" r="14" stroke="none" />
        <circle cx="256" cy="290" r="22" fill="none" stroke-width="20" />
    """,

    "face-heart": """
        <!-- Heart / Love -->
        <path d="M256 360 L180 280 C150 250 150 200 185 170 C220 140 245 170 256 190 C267 170 292 140 327 170 C362 200 362 250 332 280 Z" fill="none" stroke-width="28" stroke-linejoin="round" />
    """,

    "face-neutral": """
        <!-- Neutral -->
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <circle cx="215" cy="225" r="14" stroke="none" />
        <circle cx="297" cy="225" r="14" stroke="none" />
        <line x1="210" y1="285" x2="302" y2="285" stroke-width="22" stroke-linecap="round" />
    """
}

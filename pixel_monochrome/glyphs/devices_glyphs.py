# SPDX-License-Identifier: GPL-3.0-only
"""
Material You Rounded Device Glyphs for GNOME.
Canvas: 512x512.
All glyphs designed with clean rounded geometry.
"""

# Template for devices: rounded container or direct device icon
DEVICE_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%">
  <rect x="56" y="56" width="400" height="400" rx="96" fill="__DEVICE_BODY__" />
  <g fill="__DEVICE_GLYPH__" stroke="__DEVICE_GLYPH__">
    {glyph}
  </g>
</svg>"""

DEVICE_GLYPHS: dict[str, str] = {
    "computer": """
        <!-- Computer Monitor & Stand -->
        <rect x="156" y="156" width="200" height="144" rx="20" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="256" y1="300" x2="256" y2="345" stroke-width="26" stroke-linecap="round" />
        <line x1="210" y1="345" x2="302" y2="345" stroke-width="26" stroke-linecap="round" />
    """,

    "laptop": """
        <!-- Laptop -->
        <rect x="176" y="170" width="160" height="115" rx="18" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M140 325 L160 300 H352 L372 325 C375 329 372 335 365 335 H147 C140 335 137 329 140 325 Z" fill="none" stroke-width="24" stroke-linejoin="round" />
        <line x1="236" y1="305" x2="276" y2="305" stroke-width="20" stroke-linecap="round" />
    """,

    "drive-harddisk": """
        <!-- Hard Disk Drive -->
        <rect x="166" y="146" width="180" height="220" rx="28" fill="none" stroke-width="26" stroke-linejoin="round" />
        <circle cx="256" cy="235" r="52" fill="none" stroke-width="24" />
        <circle cx="256" cy="235" r="16" stroke="none" />
        <line x1="195" y1="330" x2="225" y2="330" stroke-width="20" stroke-linecap="round" />
        <circle cx="310" cy="330" r="10" stroke="none" />
    """,

    "media-flash": """
        <!-- USB Flash Drive -->
        <rect x="216" y="130" width="80" height="70" rx="10" fill="none" stroke-width="24" stroke-linejoin="round" />
        <rect x="196" y="195" width="120" height="175" rx="24" fill="none" stroke-width="26" stroke-linejoin="round" />
        <circle cx="240" cy="165" r="7" stroke="none" />
        <circle cx="272" cy="165" r="7" stroke="none" />
        <line x1="236" y1="335" x2="276" y2="335" stroke-width="20" stroke-linecap="round" />
    """,

    "media-optical": """
        <!-- CD / DVD Disc -->
        <circle cx="256" cy="256" r="110" fill="none" stroke-width="26" />
        <circle cx="256" cy="256" r="36" fill="none" stroke-width="24" />
        <circle cx="256" cy="256" r="14" stroke="none" />
    """,

    "phone": """
        <!-- Smartphone -->
        <rect x="186" y="146" width="140" height="220" rx="32" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="236" y1="175" x2="276" y2="175" stroke-width="18" stroke-linecap="round" />
        <line x1="236" y1="335" x2="276" y2="335" stroke-width="18" stroke-linecap="round" />
    """,

    "audio-headphones": """
        <!-- Over-ear Headphones -->
        <path d="M166 260 V226 C166 176 206 136 256 136 C306 136 346 176 346 226 V260" fill="none" stroke-width="26" stroke-linecap="round" />
        <rect x="146" y="250" width="40" height="75" rx="18" stroke="none" />
        <rect x="326" y="250" width="40" height="75" rx="18" stroke="none" />
    """,

    "video-display": """
        <!-- TV / Display -->
        <rect x="146" y="160" width="220" height="150" rx="22" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="256" y1="310" x2="256" y2="350" stroke-width="26" stroke-linecap="round" />
        <line x1="200" y1="350" x2="312" y2="350" stroke-width="26" stroke-linecap="round" />
    """,

    "input-keyboard": """
        <!-- Keyboard -->
        <rect x="146" y="180" width="220" height="152" rx="24" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="180" y1="225" x2="210" y2="225" stroke-width="18" stroke-linecap="round" />
        <line x1="235" y1="225" x2="275" y2="225" stroke-width="18" stroke-linecap="round" />
        <line x1="300" y1="225" x2="330" y2="225" stroke-width="18" stroke-linecap="round" />
        <line x1="195" y1="280" x2="315" y2="280" stroke-width="18" stroke-linecap="round" />
    """,

    "input-mouse": """
        <!-- Mouse -->
        <rect x="186" y="156" width="140" height="200" rx="60" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="256" y1="156" x2="256" y2="235" stroke-width="22" stroke-linecap="round" />
        <line x1="186" y1="240" x2="326" y2="240" stroke-width="22" />
    """,

    "printer": """
        <!-- Printer -->
        <rect x="186" y="145" width="140" height="55" rx="12" fill="none" stroke-width="24" stroke-linejoin="round" />
        <rect x="156" y="195" width="200" height="110" rx="22" fill="none" stroke-width="26" stroke-linejoin="round" />
        <rect x="186" y="270" width="140" height="75" rx="12" fill="none" stroke-width="24" stroke-linejoin="round" />
        <circle cx="320" cy="235" r="10" stroke="none" />
    """,

    "network-wireless": """
        <!-- Wi-Fi -->
        <path d="M156 195 C215 145 297 145 356 195" fill="none" stroke-width="26" stroke-linecap="round" />
        <path d="M190 240 C230 205 282 205 322 240" fill="none" stroke-width="26" stroke-linecap="round" />
        <path d="M225 285 C243 270 269 270 287 285" fill="none" stroke-width="26" stroke-linecap="round" />
        <circle cx="256" cy="335" r="16" stroke="none" />
    """,

    "network-wired": """
        <!-- Ethernet Port -->
        <rect x="166" y="170" width="180" height="150" rx="24" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M206 320 V270 H226 V290 H286 V270 H306 V320" fill="none" stroke-width="20" stroke-linejoin="round" />
        <line x1="240" y1="215" x2="240" y2="245" stroke-width="18" stroke-linecap="round" />
        <line x1="272" y1="215" x2="272" y2="245" stroke-width="18" stroke-linecap="round" />
    """,

    "battery": """
        <!-- Battery -->
        <rect x="166" y="186" width="170" height="140" rx="26" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M336 230 C345 230 352 238 352 246 V266 C352 274 345 282 336 282" fill="none" stroke-width="22" stroke-linecap="round" />
        <line x1="215" y1="230" x2="215" y2="282" stroke-width="22" stroke-linecap="round" />
        <line x1="251" y1="230" x2="251" y2="282" stroke-width="22" stroke-linecap="round" />
    """
}

DEVICE_ALIASES: dict[str, str] = {
    "system": "computer",
    "computer": "computer",
    "laptop": "laptop",
    "drive-harddisk-system": "drive-harddisk",
    "drive-harddisk-solidstate": "drive-harddisk",
    "drive-harddisk-ieee1394": "drive-harddisk",
    "drive-harddisk-usb": "drive-harddisk",
    "drive-removable-media": "media-flash",
    "media-flash": "media-flash",
    "media-flash-sd": "media-flash",
    "media-optical": "media-optical",
    "drive-optical": "media-optical",
    "phone": "phone",
    "smartphone": "phone",
    "tablet": "phone",
    "audio-headset": "audio-headphones",
    "audio-headphones": "audio-headphones",
    "display": "video-display",
    "video-display": "video-display",
    "monitor": "video-display",
    "tv": "video-display",
    "input-keyboard": "input-keyboard",
    "input-mouse": "input-mouse",
    "input-touchpad": "input-mouse",
    "input-gaming": "input-mouse",
    "printer": "printer",
    "scanner": "printer",
    "modem": "network-wired",
    "network-wireless": "network-wireless",
    "network-wired": "network-wired",
    "battery": "battery",
    "ac-adapter": "battery",
    "ups": "battery",
}

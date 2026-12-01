# SPDX-License-Identifier: GPL-3.0-only
"""
Material You Status Glyphs for GNOME.
Contains vector definitions for status indicators (volume, battery, wifi, bluetooth, dialogs).
Canvas: 512x512.
"""

STATUS_GLYPHS_512: dict[str, str] = {
    "audio-volume-high": """
        <!-- Speaker with full sound waves -->
        <path d="M165 215 H210 L275 160 V352 L210 297 H165 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M315 205 C335 220 345 240 345 256 C345 272 335 292 315 307" fill="none" stroke-width="26" stroke-linecap="round" />
        <path d="M345 170 C380 195 395 225 395 256 C395 287 380 317 345 342" fill="none" stroke-width="26" stroke-linecap="round" />
    """,

    "audio-volume-medium": """
        <path d="M165 215 H210 L275 160 V352 L210 297 H165 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M315 205 C335 220 345 240 345 256 C345 272 335 292 315 307" fill="none" stroke-width="26" stroke-linecap="round" />
    """,

    "audio-volume-low": """
        <path d="M165 215 H210 L275 160 V352 L210 297 H165 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M315 225 C325 235 330 245 330 256 C330 267 325 277 315 287" fill="none" stroke-width="26" stroke-linecap="round" />
    """,

    "audio-volume-muted": """
        <path d="M165 215 H210 L275 160 V352 L210 297 H165 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="315" y1="225" x2="365" y2="287" stroke-width="26" stroke-linecap="round" />
        <line x1="365" y1="225" x2="315" y2="287" stroke-width="26" stroke-linecap="round" />
    """,

    "battery-full": """
        <rect x="175" y="156" width="140" height="200" rx="26" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M225 156 V135 C225 130 230 126 236 126 H276 C282 126 287 130 287 135 V156" fill="none" stroke-width="22" stroke-linejoin="round" />
        <rect x="195" y="180" width="100" height="152" rx="14" stroke="none" />
    """,

    "battery-good": """
        <rect x="175" y="156" width="140" height="200" rx="26" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M225 156 V135 C225 130 230 126 236 126 H276 C282 126 287 130 287 135 V156" fill="none" stroke-width="22" stroke-linejoin="round" />
        <rect x="195" y="225" width="100" height="107" rx="14" stroke="none" />
    """,

    "battery-low": """
        <rect x="175" y="156" width="140" height="200" rx="26" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M225 156 V135 C225 130 230 126 236 126 H276 C282 126 287 130 287 135 V156" fill="none" stroke-width="22" stroke-linejoin="round" />
        <rect x="195" y="285" width="100" height="47" rx="12" stroke="none" />
    """,

    "battery-charging": """
        <rect x="175" y="156" width="140" height="200" rx="26" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M225 156 V135 C225 130 230 126 236 126 H276 C282 126 287 130 287 135 V156" fill="none" stroke-width="22" stroke-linejoin="round" />
        <polygon points="255 190 225 255 255 255 235 322 285 245 255 245" stroke="none" />
    """,

    "network-wireless-signal-excellent": """
        <path d="M156 195 C215 145 297 145 356 195" fill="none" stroke-width="26" stroke-linecap="round" />
        <path d="M190 240 C230 205 282 205 322 240" fill="none" stroke-width="26" stroke-linecap="round" />
        <path d="M225 285 C243 270 269 270 287 285" fill="none" stroke-width="26" stroke-linecap="round" />
        <circle cx="256" cy="335" r="16" stroke="none" />
    """,

    "bluetooth-active": """
        <path d="M220 195 L292 256 L256 292 V140 L292 176 L220 237" fill="none" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "dialog-information": """
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <circle cx="256" cy="205" r="14" stroke="none" />
        <line x1="256" y1="245" x2="256" y2="310" stroke-width="24" stroke-linecap="round" />
    """,

    "dialog-warning": """
        <path d="M256 150 L362 335 C367 344 360 355 350 355 H162 C152 355 145 344 150 335 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="256" y1="220" x2="256" y2="280" stroke-width="24" stroke-linecap="round" />
        <circle cx="256" cy="315" r="12" stroke="none" />
    """,

    "dialog-error": """
        <circle cx="256" cy="256" r="100" fill="none" stroke-width="26" />
        <line x1="205" y1="205" x2="307" y2="307" stroke-width="26" stroke-linecap="round" />
        <line x1="307" y1="205" x2="205" y2="307" stroke-width="26" stroke-linecap="round" />
    """
}

STATUS_ALIASES: dict[str, str] = {
    "audio-volume-high": "audio-volume-high",
    "audio-volume-medium": "audio-volume-medium",
    "audio-volume-low": "audio-volume-low",
    "audio-volume-muted": "audio-volume-muted",
    "audio-volume-off": "audio-volume-muted",
    "battery-full": "battery-full",
    "battery-good": "battery-good",
    "battery-low": "battery-low",
    "battery-caution": "battery-low",
    "battery-empty": "battery-low",
    "battery-charging": "battery-charging",
    "network-wireless-signal-excellent": "network-wireless-signal-excellent",
    "network-wireless-signal-good": "network-wireless-signal-excellent",
    "network-wireless-signal-ok": "network-wireless-signal-excellent",
    "network-wireless-signal-weak": "network-wireless-signal-excellent",
    "network-wireless-signal-none": "network-wireless-signal-excellent",
    "network-wireless-connected": "network-wireless-signal-excellent",
    "network-wireless-offline": "network-wireless-signal-excellent",
    "bluetooth-active": "bluetooth-active",
    "bluetooth-disabled": "bluetooth-active",
    "bluetooth-offline": "bluetooth-active",
    "dialog-information": "dialog-information",
    "dialog-warning": "dialog-warning",
    "dialog-error": "dialog-error",
    "dialog-question": "dialog-information",
}

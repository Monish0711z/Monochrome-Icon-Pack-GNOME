# SPDX-License-Identifier: GPL-3.0-only
"""
Material You Action Glyphs for GNOME.
Contains vector definitions for scalable and symbolic actions.
Canvas: 512x512 for scalable, 16x16 for symbolic.
"""

ACTION_GLYPHS_512: dict[str, str] = {
    "document-new": """
        <path d="M175 140 H295 L347 192 V352 C347 363 338 372 327 372 H175 C164 372 155 363 155 352 V160 C155 149 164 140 175 140 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="256" y1="230" x2="256" y2="300" stroke-width="26" stroke-linecap="round" />
        <line x1="221" y1="265" x2="291" y2="265" stroke-width="26" stroke-linecap="round" />
    """,

    "document-open": """
        <path d="M140 180 C140 168 150 158 162 158 H215 L235 185 H350 C362 185 372 195 372 207 V330 C372 342 362 352 350 352 H162 C150 352 140 342 140 330 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M140 235 H372" stroke-width="24" />
    """,

    "document-save": """
        <path d="M165 140 H315 L347 172 V352 C347 363 338 372 327 372 H165 C154 372 145 363 145 352 V160 C145 149 154 140 165 140 Z" fill="none" stroke-width="26" stroke-linejoin="round" />
        <rect x="185" y="140" width="100" height="70" rx="10" fill="none" stroke-width="20" />
        <rect x="180" y="270" width="152" height="102" rx="12" fill="none" stroke-width="22" />
    """,

    "edit-copy": """
        <rect x="205" y="205" width="152" height="152" rx="24" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M165 295 V167 C165 155 175 145 187 145 H315" fill="none" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "edit-cut": """
        <circle cx="205" cy="320" r="28" fill="none" stroke-width="24" />
        <circle cx="307" cy="320" r="28" fill="none" stroke-width="24" />
        <line x1="225" y1="300" x2="330" y2="160" stroke-width="24" stroke-linecap="round" />
        <line x1="287" y1="300" x2="182" y2="160" stroke-width="24" stroke-linecap="round" />
    """,

    "edit-paste": """
        <rect x="175" y="195" width="162" height="172" rx="24" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M210 195 V165 C210 154 219 145 230 145 H282 C293 145 302 154 302 165 V195" fill="none" stroke-width="24" stroke-linecap="round" />
    """,

    "edit-delete": """
        <path d="M185 195 L195 352 C196 363 205 372 216 372 H296 C307 372 316 363 317 352 L327 195" fill="none" stroke-width="26" stroke-linejoin="round" />
        <line x1="160" y1="195" x2="352" y2="195" stroke-width="26" stroke-linecap="round" />
        <path d="M225 195 V170 C225 160 233 152 243 152 H269 C279 152 287 160 287 170 V195" fill="none" stroke-width="24" stroke-linejoin="round" />
    """,

    "edit-undo": """
        <path d="M295 320 C295 250 250 210 185 210" fill="none" stroke-width="28" stroke-linecap="round" />
        <polyline points="225 170 175 210 225 250" fill="none" stroke-width="28" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "edit-redo": """
        <path d="M217 320 C217 250 262 210 327 210" fill="none" stroke-width="28" stroke-linecap="round" />
        <polyline points="287 170 337 210 287 250" fill="none" stroke-width="28" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "edit-find": """
        <circle cx="235" cy="235" r="70" fill="none" stroke-width="28" />
        <line x1="285" y1="285" x2="355" y2="355" stroke-width="32" stroke-linecap="round" />
    """,

    "view-refresh": """
        <path d="M340 215 C325 180 295 156 256 156 C201 156 156 201 156 256 C156 311 201 356 256 356 C305 356 345 320 354 275" fill="none" stroke-width="28" stroke-linecap="round" />
        <polyline points="305 215 345 215 345 175" fill="none" stroke-width="28" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "zoom-in": """
        <circle cx="235" cy="235" r="70" fill="none" stroke-width="28" />
        <line x1="285" y1="285" x2="355" y2="355" stroke-width="32" stroke-linecap="round" />
        <line x1="235" y1="205" x2="235" y2="265" stroke-width="24" stroke-linecap="round" />
        <line x1="205" y1="235" x2="265" y2="235" stroke-width="24" stroke-linecap="round" />
    """,

    "zoom-out": """
        <circle cx="235" cy="235" r="70" fill="none" stroke-width="28" />
        <line x1="285" y1="285" x2="355" y2="355" stroke-width="32" stroke-linecap="round" />
        <line x1="205" y1="235" x2="265" y2="235" stroke-width="24" stroke-linecap="round" />
    """,

    "window-close": """
        <line x1="185" y1="185" x2="327" y2="327" stroke-width="32" stroke-linecap="round" />
        <line x1="327" y1="185" x2="185" y2="327" stroke-width="32" stroke-linecap="round" />
    """,

    "media-playback-start": """
        <polygon points="205 175 337 256 205 337" fill="__GLYPH_COLOR__" stroke="__GLYPH_COLOR__" stroke-width="20" stroke-linejoin="round" />
    """,

    "media-playback-pause": """
        <rect x="195" y="175" width="40" height="162" rx="14" fill="__GLYPH_COLOR__" stroke="none" />
        <rect x="277" y="175" width="40" height="162" rx="14" fill="__GLYPH_COLOR__" stroke="none" />
    """,

    "list-add": """
        <line x1="256" y1="175" x2="256" y2="337" stroke-width="32" stroke-linecap="round" />
        <line x1="175" y1="256" x2="337" y2="256" stroke-width="32" stroke-linecap="round" />
    """,

    "list-remove": """
        <line x1="175" y1="256" x2="337" y2="256" stroke-width="32" stroke-linecap="round" />
    """,

    "go-next": """
        <path d="M225 175 L307 256 L225 337" fill="none" stroke-width="32" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "go-previous": """
        <path d="M287 175 L205 256 L287 337" fill="none" stroke-width="32" stroke-linecap="round" stroke-linejoin="round" />
    """,

    "system-lock-screen": """
        <rect x="180" y="235" width="152" height="122" rx="24" fill="none" stroke-width="26" stroke-linejoin="round" />
        <path d="M210 235 V195 C210 170 230 150 256 150 C282 150 302 170 302 195 V235" fill="none" stroke-width="26" stroke-linecap="round" />
        <circle cx="256" cy="285" r="14" fill="__GLYPH_COLOR__" stroke="none" />
    """,

    "system-shutdown": """
        <path d="M205 195 C185 215 175 240 175 270 C175 315 211 352 256 352 C301 352 337 315 337 270 C337 240 327 215 307 195" fill="none" stroke-width="28" stroke-linecap="round" />
        <line x1="256" y1="155" x2="256" y2="255" stroke-width="28" stroke-linecap="round" />
    """
}

ACTION_ALIASES: dict[str, str] = {
    "document-new": "document-new",
    "document-open": "document-open",
    "document-save": "document-save",
    "document-save-as": "document-save",
    "document-print": "document-save",
    "document-properties": "document-open",
    "edit-copy": "edit-copy",
    "edit-cut": "edit-cut",
    "edit-paste": "edit-paste",
    "edit-delete": "edit-delete",
    "edit-clear": "edit-delete",
    "edit-undo": "edit-undo",
    "edit-redo": "edit-redo",
    "edit-find": "edit-find",
    "system-search": "edit-find",
    "view-refresh": "view-refresh",
    "zoom-in": "zoom-in",
    "zoom-out": "zoom-out",
    "zoom-original": "edit-find",
    "zoom-fit-best": "edit-find",
    "window-close": "window-close",
    "process-stop": "window-close",
    "media-playback-start": "media-playback-start",
    "media-playback-pause": "media-playback-pause",
    "media-playback-stop": "window-close",
    "list-add": "list-add",
    "list-remove": "list-remove",
    "go-next": "go-next",
    "go-previous": "go-previous",
    "go-up": "go-previous",
    "go-down": "go-next",
    "system-lock-screen": "system-lock-screen",
    "system-shutdown": "system-shutdown",
    "system-restart": "view-refresh",
    "system-log-out": "go-previous",
}

# SPDX-License-Identifier: GPL-3.0-only
"""Public curated core; unverified embedded brand paths are not distributed.

Other application logos are extracted from the user's installed apps at runtime.
Papirus/Tela adaptations are credited in THIRD_PARTY_NOTICES.md.
"""

APP_GLYPHS: dict[str, str] = {'customize-icons': '\n'
                    '        <!-- Customize Icons: three adaptive tiles and a half-tone color dial. -->\n'
                    '        <g fill="none" stroke="__GLYPH_COLOR__" stroke-width="22" '
                    'stroke-linejoin="round">\n'
                    '          <rect x="146" y="146" width="88" height="88" rx="24" />\n'
                    '          <rect x="146" y="278" width="88" height="88" rx="24" />\n'
                    '          <circle cx="322" cy="322" r="44" />\n'
                    '        </g>\n'
                    '        <g fill="__GLYPH_COLOR__" stroke="none">\n'
                    '          <rect x="270" y="135" width="104" height="110" rx="30" />\n'
                    '          <path d="M322 278 A44 44 0 0 1 322 366 Z" />\n'
                    '        </g>\n'
                    '    ',
 'firewall': '\n'
             '        <!-- Firewall Configuration: a protective shield with brickwork.\n'
             '             Artwork only; no firewall settings or launcher commands change. -->\n'
             '        <path d="M256 132 C286 150 318 162 350 172 V242\n'
             '                 C350 308 316 355 256 388\n'
             '                 C196 355 162 308 162 242 V172\n'
             '                 C194 162 226 150 256 132 Z"\n'
             '              fill="none" stroke="__GLYPH_COLOR__" stroke-width="24"\n'
             '              stroke-linecap="round" stroke-linejoin="round" />\n'
             '        <g fill="none" stroke="__GLYPH_COLOR__" stroke-width="18"\n'
             '           stroke-linecap="round" stroke-linejoin="round">\n'
             '          <path d="M194 224 H318 M204 278 H308" />\n'
             '          <path d="M256 184 V224 M226 224 V278 M286 224 V278 M256 278 V334" />\n'
             '        </g>\n'
             '    ',
 'nautilus': '\n'
             '        <!-- Papirus-inspired Files: three stepped folders in a front holder.\n'
             '             Background-colored seams retain the layers using only two tones. -->\n'
             '        <g fill="__GLYPH_COLOR__" stroke="__CONTAINER_COLOR__" stroke-width="12" '
             'stroke-linejoin="round">\n'
             '          <rect x="180" y="132" width="152" height="136" rx="14" />\n'
             '          <rect x="168" y="160" width="176" height="136" rx="14" />\n'
             '          <rect x="156" y="188" width="200" height="136" rx="14" />\n'
             '          <rect x="144" y="216" width="224" height="158" rx="20" />\n'
             '        </g>\n'
             '        <rect x="220" y="286" width="72" height="18" rx="9"\n'
             '              fill="__CONTAINER_COLOR__" stroke="none" />\n'
             '    ',
 'software': '\n'
             '        <!-- Tela-style Software: tall rounded bag with its inset U handle.\n'
             '             Based on Tela/scalable/apps/gnome-software.svg; color overlays are\n'
             '             omitted so the silhouette and handle use exactly two theme tones. -->\n'
             '        <rect x="144" y="135" width="224" height="242" rx="28"\n'
             '              fill="__GLYPH_COLOR__" stroke="none" />\n'
             '        <path d="M200 177 C200 208 225 233 256 233\n'
             '                 C287 233 312 208 312 177"\n'
             '              fill="none" stroke="__CONTAINER_COLOR__" stroke-width="14"\n'
             '              stroke-linecap="butt" />\n'
             '    ',
 'terminal': '\n'
             '        <!-- Terminal: centered window, open prompt and short baseline -->\n'
             '        <g fill="none" stroke="__GLYPH_COLOR__" stroke-width="24" stroke-linecap="round" '
             'stroke-linejoin="round">\n'
             '          <rect x="140" y="152" width="232" height="208" rx="38" />\n'
             '          <path d="M190 218 L234 256 L190 294" />\n'
             '          <path d="M266 294 H316" />\n'
             '        </g>\n'
             '    ',
 'ptyxis': '\n'
           '        <!-- Ptyxis: Minimal Container Terminal with bold prompt and cursor -->\n'
           '        <g stroke-linecap="round" stroke-linejoin="round">\n'
           '          <rect x="140" y="146" width="232" height="220" rx="36" fill="none" '
           'stroke="__GLYPH_COLOR__" stroke-width="24" />\n'
           '          <path d="M190 218 L234 256 L190 294" fill="none" stroke="__GLYPH_COLOR__" '
           'stroke-width="24" />\n'
           '          <line x1="266" y1="294" x2="316" y2="294" stroke="__GLYPH_COLOR__" stroke-width="24" '
           '/>\n'
           '        </g>\n'
           '    ',
 'text-editor': '\n'
                '        <!-- Text Editor: page with text lines and a typing caret cursor -->\n'
                '        <g fill="none" stroke="__GLYPH_COLOR__" stroke-linecap="round" '
                'stroke-linejoin="round">\n'
                '          <rect x="150" y="132" width="212" height="248" rx="36" stroke-width="22" />\n'
                '          <line x1="196" y1="200" x2="316" y2="200" stroke-width="22" />\n'
                '          <line x1="196" y1="246" x2="316" y2="246" stroke-width="22" />\n'
                '          <line x1="196" y1="292" x2="250" y2="292" stroke-width="24" />\n'
                '        </g>\n'
                '        <!-- Insertion caret at the end of the last line -->\n'
                '        <line x1="300" y1="270" x2="300" y2="314" stroke="__GLYPH_COLOR__" '
                'stroke-width="18" stroke-linecap="round" />\n'
                '    ',
 'disks': '<g fill="none" stroke="__GLYPH_COLOR__" stroke-width="24.0" stroke-linejoin="round" '
          'stroke-linecap="round">\n'
          '        <!-- Disks: Hard drive platter -->\n'
          '        <rect x="164" y="140" width="184" height="232" rx="34" fill="none" '
          'stroke="__GLYPH_COLOR__" stroke-width="24" />\n'
          '        <circle cx="256" cy="230" r="48" fill="none" stroke="__GLYPH_COLOR__" stroke-width="22" '
          '/>\n'
          '        <circle cx="256" cy="230" r="14" fill="none" />\n'
          '        <line x1="208" y1="328" x2="226" y2="328" stroke="__GLYPH_COLOR__" stroke-width="20" '
          'stroke-linecap="round" fill="none" />\n'
          '    </g>',
 'generic-app': '<!-- Generic App: four original rounded tiles -->\n'
                ' <g fill="__GLYPH_COLOR__" stroke="none">\n'
                ' <rect x="146" y="146" width="88" height="88" rx="24"/><rect x="278" y="146" width="88" '
                'height="88" rx="24"/>\n'
                ' <rect x="146" y="278" width="88" height="88" rx="24"/><rect x="278" y="278" width="88" '
                'height="88" rx="24"/></g>',
 'settings': '<!-- Original settings dial with eight rounded spokes -->\n'
             ' <g fill="none" stroke="__GLYPH_COLOR__" stroke-width="24" stroke-linecap="round">\n'
             ' <circle cx="256" cy="256" r="78"/><circle cx="256" cy="256" r="26"/>\n'
             ' <path d="M256 138V178 M256 334V374 M138 256H178 M334 256H374 M173 173L200 200 M312 312L339 '
             '339 M173 339L200 312 M312 200L339 173"/></g>',
 'mail': '<!-- Original rounded envelope -->\n'
         ' <g fill="none" stroke="__GLYPH_COLOR__" stroke-width="24" stroke-linecap="round" '
         'stroke-linejoin="round">\n'
         ' <rect x="138" y="170" width="236" height="172" rx="32"/>\n'
         ' <path d="M150 186L244 264Q256 274 268 264L362 186"/></g>',
 'calculator': '<!-- Original calculator: display and four generous keys -->\n'
               ' <g fill="none" stroke="__GLYPH_COLOR__" stroke-width="24" stroke-linejoin="round"><rect '
               'x="166" y="128" width="180" height="256" rx="32"/>\n'
               ' <path d="M198 194H314" stroke-linecap="round"/></g>\n'
               ' <g fill="__GLYPH_COLOR__" stroke="none"><circle cx="220" cy="268" r="14"/><circle cx="292" '
               'cy="268" r="14"/><circle cx="220" cy="334" r="14"/><circle cx="292" cy="334" r="14"/></g>'}

KEEP_FILLED = {"customize-icons", "software", "nautilus", "generic-app"}
KEEP_AS_IS = {"calculator"}

APP_ALIASES: dict[str, str] = {'Ptyxis': 'ptyxis',
 'alacritty': 'terminal',
 'anaconda-gnome-control-center': 'settings',
 'app-store': 'software',
 'calc': 'calculator',
 'calculator': 'calculator',
 'com.raggesilver.BlackBox': 'terminal',
 'console': 'terminal',
 'customize-icons': 'customize-icons',
 'disks': 'disks',
 'email': 'mail',
 'evolution': 'mail',
 'file-manager': 'nautilus',
 'firewall': 'firewall',
 'firewall-config': 'firewall',
 'gedit': 'text-editor',
 'generic-app': 'generic-app',
 'gnome-calculator': 'calculator',
 'gnome-color-manager': 'settings',
 'gnome-control-center': 'settings',
 'gnome-disk-utility': 'disks',
 'gnome-disks': 'disks',
 'gnome-settings': 'settings',
 'gnome-software': 'software',
 'gnome-terminal': 'terminal',
 'gufw': 'firewall',
 'io.github.pixelmonochrome.Customize': 'customize-icons',
 'kitty': 'terminal',
 'mail': 'mail',
 'mail-client': 'mail',
 'nautilus': 'nautilus',
 'nemo': 'nautilus',
 'org.gnome.Calculator': 'calculator',
 'org.gnome.Console': 'terminal',
 'org.gnome.DiskUtility': 'disks',
 'org.gnome.Evolution': 'mail',
 'org.gnome.Evolution.desktop': 'mail',
 'org.gnome.Nautilus': 'nautilus',
 'org.gnome.Ptyxis': 'ptyxis',
 'org.gnome.Settings': 'settings',
 'org.gnome.Software': 'software',
 'org.gnome.Terminal': 'terminal',
 'org.gnome.TextEditor': 'text-editor',
 'org.gnome.gedit': 'text-editor',
 'org.mozilla.Thunderbird': 'mail',
 'pcmanfm': 'nautilus',
 'pixel-monochrome-customize': 'customize-icons',
 'preferences-desktop': 'settings',
 'preferences-system': 'settings',
 'ptyxis': 'ptyxis',
 'settings': 'settings',
 'software': 'software',
 'system-file-manager': 'nautilus',
 'system-settings': 'settings',
 'system-software-install': 'software',
 'terminal': 'terminal',
 'text-editor': 'text-editor',
 'thunar': 'nautilus',
 'thunderbird': 'mail',
 'utilities-terminal': 'terminal',
 'xterm': 'terminal'}

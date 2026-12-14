<div align="center">

# Monochrome Icon Pack GNOME

**Your wallpaper. Your colors. Your kind of GNOME.**

A Material You-inspired icon pack with wallpaper-aware colors, seven shapes,
and a native app to make it yours.

![Beta](https://img.shields.io/badge/status-beta-c4b5fd?style=flat-square)
![GNOME](https://img.shields.io/badge/desktop-GNOME-99c1f1?style=flat-square)
[![Checks](https://github.com/Monish0711z/Monochrome-Icon-Pack-GNOME/actions/workflows/ci.yml/badge.svg)](https://github.com/Monish0711z/Monochrome-Icon-Pack-GNOME/actions/workflows/ci.yml)
[![GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-a6d189?style=flat-square)](LICENSE)

[Install](#install) · [Shapes](#pick-your-shape) · [Customize](#make-it-yours) · [Contribute](#help-shape-the-project)

![Eight project icons shown in light and dark palettes](assets/showcase.png)

</div>

I started this because I wanted the quiet, consistent look of monochrome phone
icons on my GNOME desktop. It grew into an icon pack that follows your wallpaper,
wraps newly installed app logos in the same visual style, and gives you control
without having to edit theme files.

If you like a desktop where everything feels like it belongs together, give it a try.

## What you get

- **Colors that follow your wallpaper**, with a native GTK/libadwaita customizer.
- **Seven icon shapes**, from a simple circle to an asymmetric teardrop.
- **Automatic theming for installed apps**, including supported Flatpak launchers.
- **Light, Dark, or Follow system**, with independent foreground and background overrides.
- **A user-local installer and uninstaller** that remembers the previous icon theme.

**Current release: 0.1.0-beta.3.** Built for Fedora GNOME with a systemd user
session. Ubuntu 24.04 is the CI target; testing on more desktops is welcome.
This project changes icons. The widgets, wallpaper, and dock in my personal
screenshots are separate customizations.

## On the desktop

The same GNOME setup with dark and light icon palettes, shown in Files and the app grid.

### Dark icons

Near-charcoal tiles carry a very subtle wallpaper tint. A fine, low-opacity outline
follows the edges and corners, while the foreground stays easy to read.

![Dark monochrome folders and dock icons in Files, in a cropped desktop view](assets/desktop-files.png)

![GNOME app grid with dark monochrome tiles and faint outlines](assets/app-grid-dark.png)

### Light icons

Soft, light backgrounds pair with dark foregrounds and a clean, border-free finish.
The icon appearance can be selected independently of the surrounding desktop theme.

![Light monochrome folders, documents, and dock icons in Files](assets/desktop-files-light.png)

![GNOME app grid with light monochrome tiles and dark foregrounds](assets/app-grid-light.png)

Both palettes follow wallpaper colors; the neutral wallpaper here produces a
grayscale look. The wallpaper, dock, Shell, and window styling are separate from
the icon pack. App logos shown here are generated locally from installed applications.

## Pick your shape

![Circle, Squircle, Rounded square, Teardrop, Hexagon, Pebble and Square, each shown in light and dark colors](assets/shapes.png)

**Pebble** is the default. Every shape uses the same palette and app glyphs, so
switching shapes keeps the collection consistent.

```bash
pixel-monochrome --list-shapes
pixel-monochrome --shape squircle
```

Available names: `circle`, `squircle`, `rounded-square`, `teardrop`, `hexagon`,
`pebble`, and `square`.

## Install

### 1. Install dependencies

Use your distribution's Python and GTK packages.

<details open>
<summary><strong>Fedora GNOME</strong></summary>

```bash
sudo dnf install python3-gobject python3-pillow python3-cairo gtk4 libadwaita librsvg2 gdk-pixbuf2-modules gtk-update-icon-cache
```

</details>

<details>
<summary><strong>Ubuntu 24.04+</strong></summary>

```bash
sudo apt install python3-gi python3-gi-cairo python3-cairo python3-pil gir1.2-gtk-4.0 gir1.2-adw-1 gir1.2-rsvg-2.0 libgtk-3-bin gsettings-desktop-schemas
```

Ubuntu desktop testing is still needed; the automated checks run on Ubuntu 24.04.

</details>

### 2. Download and install

Download the ZIP from the [latest beta release](https://github.com/Monish0711z/Monochrome-Icon-Pack-GNOME/releases/tag/v0.1.0-beta.3), extract it, and open a
terminal in the extracted folder:

```bash
./install.sh
```

Or clone it with Git:

```bash
git clone https://github.com/Monish0711z/Monochrome-Icon-Pack-GNOME.git
cd Monochrome-Icon-Pack-GNOME
./install.sh
```

The installer builds and applies the icon themes, adds **Customize Icons** to your
app grid, and enables a user service to watch wallpapers and application installs.
It runs without root privileges. You can move or remove the source folder afterward.

Open **Customize Icons** to choose your colors, or launch it from a terminal:

```bash
pixel-monochrome --customize
```

If the command isn't found, add `~/.local/bin` to your PATH or use
`~/.local/bin/pixel-monochrome` directly.

<details>
<summary><strong>Installation options and requirements</strong></summary>

```bash
./install.sh --no-activate   # Install without selecting the icon theme
./install.sh --no-service   # Update icons manually
./install.sh --with-shell   # Also install experimental GNOME Shell styling
```

The default installer leaves GNOME Shell styling alone. Experimental Shell styling
requires the User Themes extension and an extractable system stylesheet; support
varies by GNOME version. Icon-only installation is recommended for this beta.

Requirements: Python 3.10+, Pillow, PyGObject, PyCairo, GTK 4.10+, libadwaita 1.4+,
librsvg/GdkPixbuf SVG support, GNOME settings schemas, `gtk-update-icon-cache`,
and a systemd user session. Use system Python rather than a virtual environment.

Program files live in `~/.local/share/pixel-monochrome/app`; the command lives in
`~/.local/bin`. Installation stops before replacing an unmanaged development
installation. Try this release in a separate account if you already have one.

</details>

## Make it yours

![The native Customize Icons app](assets/customizer.png)

The customizer shows up to five wallpaper colors ranked by prominence, a live
preview, and separate foreground/background pickers. Explore freely, then press
**Apply colors** when you're happy with the result.

| Appearance | Icon background | Icon foreground |
| :--- | :--- | :--- |
| Light | Soft wallpaper-derived tone | Dark wallpaper-derived tone |
| Dark | Near-charcoal with a subtle wallpaper tint | Light wallpaper-derived tone |
| Follow system | Follows GNOME's light/dark preference | Matches the chosen appearance |

Dark backgrounds stay deeply dark, with only a faint reflection of the wallpaper
hue. Neutral wallpapers produce neutral charcoal. Custom colors stay pinned across wallpaper changes. **Restore defaults** returns
to automatic colors and Follow system. Folders use brighter tones to stay readable
in dark file views.

<details>
<summary><strong>Prefer the terminal?</strong></summary>

```bash
pixel-monochrome --recolor
pixel-monochrome --auto-theme
pixel-monochrome --fg '#dce4ff' --bg '#241f31'
pixel-monochrome --reset-colors
pixel-monochrome --status
pixel-monochrome --preview --output preview.png
```

`--reset-colors` removes color overrides while keeping your appearance selection.
The customizer's **Restore defaults** resets appearance too.

</details>

## What happens when you install an app?

The watcher looks for desktop launchers in standard system, user, and Flatpak
locations. It extracts the installed app's logo, places it inside your selected
shape, and applies the current palette. SVG and raster icons follow later color
changes too.

Most changes are picked up after a short debounce; a reconciliation pass about
every 30 seconds catches late icon exports and missed events.

A readable source icon and a registered desktop launcher are required. A standalone
executable download alone won't appear automatically, and complex logo extraction
can need improvement. Symbolic settings-panel icons keep their existing style.

<details>
<summary><strong>AppImage handling and troubleshooting</strong></summary>

For absolute AppImage icon paths, only the main `Icon=` field is changed in a
user-local launcher copy. Launch commands are preserved. The original path is
recorded, with an original-color hicolor fallback for other themes.

To inspect or restart the watcher:

```bash
journalctl --user -u pixel-monochrome-watcher.service -f
systemctl --user restart pixel-monochrome-watcher.service
```

When reporting a missing icon, include the app name, install method, distribution,
GNOME version, and selected shape. Remove private information from logs.

</details>

## Uninstall

```bash
pixel-monochrome --uninstall
```

This stops the watcher and removes theme directories owned by this installation.
It restores the previous icon theme if Monochrome is still selected; a theme you
chose afterward is preserved. Optional Shell styling is restored similarly.
Launcher icon references are restored where possible, with original-logo caches
retained when AppImages need them. Preferences remain for a future reinstall;
use `pixel-monochrome --uninstall --purge` to remove them too.

## Help shape the project

This started as a personal desktop project. I'd love to see what other people
make of it, and help make it work well beyond my own setup.

You don't have to write code to contribute:

- **Try it on your desktop.** Tell us your distro, GNOME version, and what worked.
- **Report a rough icon.** A small screenshot and the app's install method help a lot.
- **Improve the artwork.** Refine glyphs, spacing, and readability at small sizes.
- **Make the first install clearer.** Documentation and accessibility feedback are welcome.
- **Fix a bug.** Palette behavior, logo extraction, and installer compatibility are useful places to start.

Start with the [contribution guide](CONTRIBUTING.md), or [open an issue](https://github.com/Monish0711z/Monochrome-Icon-Pack-GNOME/issues/new/choose) with your
idea before taking on a larger change. Small, focused pull requests are welcome.

<details>
<summary><strong>Development checks and gallery generation</strong></summary>

```bash
python3 -m unittest discover -s tests -t .
python3 tools/check_install.py
python3 tools/render_readme_assets.py
```

The installation smoke test uses a temporary HOME and memory-only GNOME settings,
with activation and services disabled. CI checks syntax, tests, and isolated
installation/removal. Gallery images use project glyphs and fixed sample palettes,
so contributors can regenerate them without sharing personal desktop data.

</details>

## Credits and license

Project-authored code and artwork are licensed under [GPL-3.0](LICENSE).
The Files and Software glyphs include credited Papirus/Tela adaptations; see
[third-party notices](THIRD_PARTY_NOTICES.md) and the
[asset provenance inventory](docs/ASSET_PROVENANCE.md).

Other app logos are extracted locally from installed applications. Those marks
retain their respective rights; generated user artwork and unverified inherited
brand paths aren't shipped in this repository.

An independent project inspired by Material You. It is not affiliated with Google
or GNOME. Its palette uses a custom tonal implementation rather than Google's
HCT/Monet algorithm.

## Companion widgets and panel

[Forma · Material Widgets for GNOME](https://github.com/Monish0711z/Forma-Widgets-GNOME) brings wallpaper-inspired desktop widgets, a shared Dashboard and Performance panel, and an adaptive pill with time, weather, search and music information. Pair it with Monochrome for a coordinated desktop.

[Explore Forma and its screenshots](https://github.com/Monish0711z/Forma-Widgets-GNOME#readme).

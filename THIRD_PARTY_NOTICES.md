# Third-party notices

## Papirus-inspired Files glyph

`pixel_monochrome/glyphs/apps_glyphs.py` contains a monochrome adaptation of the
stepped-folder/front-holder motif from Papirus's `system-file-manager.svg`.
Papirus Development Team and contributors; GPL-3.0.

- Source: https://github.com/PapirusDevelopmentTeam/papirus-icon-theme
- License: https://github.com/PapirusDevelopmentTeam/papirus-icon-theme/blob/master/LICENSE
- Changes: rounded proportions, two theme color tokens, negative-space label.

## Tela-inspired Software glyph

The Software glyph adapts Tela's tall rounded bag and inset U-shaped handle.
vinceliuice and Tela contributors; GPL-3.0.

- Source: https://github.com/vinceliuice/Tela-icon-theme
- Icon: `src/scalable/apps/gnome-software.svg` (installed reference: `scalable/apps/gnome-software.svg`)
- License: https://github.com/vinceliuice/Tela-icon-theme/blob/master/COPYING
- Changes: scaled to the project's canvas; original color overlays removed;
  monochrome container/ink tokens used.

## System symbolic icons and optional Shell stylesheet

The builder may copy installed symbolic icons from Adwaita, Papirus or hicolor,
and the optional Shell feature reads the user's installed GNOME stylesheet.
Those upstream works keep their original notices/licenses. Generated theme trees
are user-local outputs, not shipped in this source release. The development
copy's bundled LGPL-2.1 GNOME stylesheet is excluded from this release.

## Brand logos and marks

The public curated core does not embed the development copy's unverified brand
paths. Those applications are handled by extracting their installed icons at
runtime. Generated icons remain user-local and are not included in this source
release. Original product names, logos and trademarks remain with their owners;
local transformation does not grant permission to redistribute generated marks.

The project is not affiliated with Google, GNOME, Microsoft, OpenAI, or the other
application vendors. See the asset inventory for the curated core's provenance.

## Original contributions

The wallpaper extraction/customization code, launcher/watcher integration, runtime
raster recoloring, original generic glyphs, and installation code are maintained
as part of Pixel Monochrome. Contributions to this project are GPL-3.0 unless a
separate applicable upstream notice states otherwise.

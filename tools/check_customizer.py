#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Check the release GUI against a private mock GNOME profile and save a preview."""
import os
from pathlib import Path
import tempfile
import sys

root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
with tempfile.TemporaryDirectory(prefix='pixel-customizer-preview-') as tmp:
    home=Path(tmp)
    os.environ.update(HOME=tmp,XDG_CONFIG_HOME=str(home/'.config'),XDG_DATA_HOME=str(home/'.local/share'),
                      XDG_CACHE_HOME=str(home/'.cache'),GSETTINGS_BACKEND='memory')
    from PIL import Image,ImageDraw
    source=home/'sample.png'
    image=Image.new('RGB',(192,96),(65,105,175))
    ImageDraw.Draw(image).rectangle((128,0,191,95),fill=(150,60,100))
    image.save(source)
    from pixel_monochrome.customizer import CustomizerWindow,rgba
    from pixel_monochrome.shapes import set_active_shape,get_color_preferences
    from gi.repository import Adw,Gio,GLib,Gtk
    set_active_shape('pebble')
    assert get_color_preferences()['scheme']=='system'
    interface=Gio.Settings.new('org.gnome.desktop.interface')
    interface.set_string('color-scheme','prefer-dark')
    background=Gio.Settings.new('org.gnome.desktop.background')
    background.set_string('picture-uri',source.as_uri())
    background.set_string('picture-uri-dark',source.as_uri())
    errors=[]
    app=Adw.Application(application_id='io.github.pixelmonochrome.ReleasePreview')
    def activate(app):
        try:
            Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.PREFER_DARK)
            window=CustomizerWindow(app)
            first_background=window.palette()[0].container_hex
            assert max(window.palette()[0].container_rgb) <= 40
            first=window.palette()[0].glyph_hex
            window.choice_buttons[1][0].set_active(True)
            assert window.palette()[0].container_hex!=first_background
            assert window.palette()[0].glyph_hex!=first
            window.channels['background'][1].set_active(False)
            window.channels['background'][2].set_rgba(rgba('#ffe0cc'))
            assert window.palette()[0].container_hex=='#ffe0cc'
            window.reset()
            assert window.scheme_names[window.scheme.get_selected()]=='system'
            assert window.palette()[0].container_hex==first_background
            window.scheme.set_selected(0)
            assert not window.palette()[0].dark_mode
            window.reset()
            window.present()
            def capture():
                try:
                    paintable=Gtk.WidgetPaintable.new(window)
                    snapshot=Gtk.Snapshot()
                    paintable.snapshot(snapshot,window.get_width(),window.get_height())
                    texture=window.get_renderer().render_texture(snapshot.to_node(),None)
                    target=root/'assets/customizer.png'
                    texture.save_to_png(str(target))
                    print('Release GUI verified: Follow system, subtly tinted dark background, dynamic foreground, manual override and reset.')
                except Exception as exc:errors.append(exc)
                window.destroy();app.quit();return False
            GLib.timeout_add(900,capture)
        except Exception as exc:errors.append(exc);app.quit()
    app.connect('activate',activate)
    app.run([])
    if errors:raise errors[0]

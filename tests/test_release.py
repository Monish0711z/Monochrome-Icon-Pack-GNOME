# SPDX-License-Identifier: GPL-3.0-only
"""Release defaults, embedded-logo recoloring and safe installation lifecycle."""
import base64
import io
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from pixel_monochrome import shapes
from pixel_monochrome.extractor import MaterialPalette, get_current_palette
from pixel_monochrome.auto_themer import generate_monochrome_svg_for_app, retemplate_app_icon
from pixel_monochrome.theme_builder import build_theme
from pixel_monochrome.release_install import (
    remember_settings, activate_icons, uninstall, write_state, read_state, locations, service_text,
)


class FakeSettings:
    def __init__(self, values):
        self.values = values
    def get_string(self, key):
        return self.values.get(key, '')
    def set_string(self, key, value):
        self.values[key] = value
        return True


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.patches = [patch('pathlib.Path.home', return_value=self.home),
                        patch.object(shapes, 'CONFIG_DIR', self.home / '.config/pixel-monochrome'),
                        patch.object(shapes, 'CONFIG_FILE', self.home / '.config/pixel-monochrome/config.json')]
        for p in self.patches:p.start()
    def tearDown(self):
        for p in reversed(self.patches):p.stop()
        self.tmp.cleanup()

    def test_new_user_follows_system_and_has_no_personal_overrides(self):
        self.assertEqual(shapes.get_color_preferences(), {'scheme':'system','wallpaper_color':0,'foreground':None,'background':None})
        with patch.dict('os.environ', {'PIXEL_MONOCHROME_SCHEME':''}):
            for dark in (False, True):
                with patch('pixel_monochrome.extractor.is_dark_color_scheme', return_value=dark):
                    p = get_current_palette(custom_hex='#3975a2')
                    self.assertEqual(p.dark_mode, dark)
                    expected = MaterialPalette((0x39, 0x75, 0xa2), dark_mode=dark)
                    self.assertEqual(p.container_hex, expected.container_hex)

    def test_dark_background_and_foreground_follow_wallpaper(self):
        palettes = [MaterialPalette(c, dark_mode=True) for c in ((180,50,80),(40,140,80),(50,80,180))]
        self.assertEqual(len({p.container_hex for p in palettes}), 3)
        self.assertEqual(len({p.glyph_hex for p in palettes}), 3)
        for p in palettes:
            self.assertEqual(p.device_body_hex, p.container_hex)

    def test_explicit_user_choice_still_overrides_dark_default(self):
        shapes.set_color_preferences(scheme='dark', foreground='#abcdef', background='#121212')
        p=get_current_palette(dark_mode=True)
        self.assertEqual((p.container_hex,p.glyph_hex),('#121212','#abcdef'))
        shapes.set_color_preferences(scheme='system')
        automatic = get_current_palette(custom_hex='#3975a2', dark_mode=True)
        self.assertEqual(automatic.container_hex, MaterialPalette((0x39,0x75,0xa2), dark_mode=True).container_hex)

    def make_raster(self):
        source=self.home/'logo.png'
        image=Image.new('RGBA',(24,24),(0,0,0,0))
        for y in range(4,20):
            for x in range(4,20):image.putpixel((x,y),(0,0,0,255))
        image.save(source)
        a=MaterialPalette((40,80,140)).with_overrides(foreground='#112233',background='#ddeeff')
        b=MaterialPalette((140,40,80)).with_overrides(foreground='#331122',background='#ffdddd')
        svg=generate_monochrome_svg_for_app(str(source),a,shape='pebble',allow_fallback=False)
        return a,b,svg

    def embedded(self, svg):
        data=re.search(r'base64,([^\"]+)',svg).group(1)
        return Image.open(io.BytesIO(base64.b64decode(data))).convert('RGBA')

    def test_raster_palette_updates_during_theme_rebuild(self):
        a,b,svg=self.make_raster()
        theme=self.home/'theme'
        build_theme(theme,a,shape='pebble')
        icon=theme/'scalable/apps/test-raster.svg'
        icon.write_text(svg)
        before=self.embedded(svg)
        build_theme(theme,b,shape='pebble')
        after=self.embedded(icon.read_text())
        self.assertNotEqual(before.tobytes(),after.tobytes())
        self.assertEqual(after.getpixel((256,256))[:3],b.glyph_rgb)
        self.assertEqual(before.getchannel('A').tobytes(),after.getchannel('A').tobytes())

    def test_variant_sync_also_updates_embedded_raster_palette(self):
        a,b,svg=self.make_raster()
        new=retemplate_app_icon(svg,'circle',b,{'container':a.container_hex,'glyph':a.glyph_hex})
        self.assertEqual(self.embedded(new).getpixel((256,256))[:3],b.glyph_rgb)
        self.assertIn('Material You Container (circle)',new)

    def test_service_paths_with_spaces_quotes_and_percent_are_escaped(self):
        text=service_text(Path('/tmp/a path/"quoted"/100%'))
        self.assertIn('WorkingDirectory="/tmp/a path/\\"quoted\\"/100%%"',text)
        self.assertNotIn('/home/',text)
        self.assertIn('-m pixel_monochrome.watcher',text)

    def test_activation_remembers_previous_theme_once(self):
        fake=FakeSettings({'icon-theme':'Original-Theme'})
        with patch('pixel_monochrome.release_install.settings',return_value=fake):
            activate_icons()
            fake.values['icon-theme']='Another-Theme'
            activate_icons()
        self.assertEqual(read_state()['previous_icon_theme'],'Original-Theme')

    def test_uninstall_restores_previous_theme_and_only_owned_directories(self):
        fake=FakeSettings({'icon-theme':'Pixel-Monochrome'})
        icons=self.home/'.local/share/icons';owned=icons/'Pixel-Monochrome';other=icons/'Pixel-Monochrome-UserCustom'
        owned.mkdir(parents=True);other.mkdir(parents=True)
        write_state({'managed_install':True,'previous_icon_theme':'Original-Theme','icon_themes':['Pixel-Monochrome']})
        with patch('pixel_monochrome.release_install.settings',return_value=fake):uninstall()
        self.assertEqual(fake.values['icon-theme'],'Original-Theme')
        self.assertFalse(owned.exists())
        self.assertTrue(other.exists())

    def test_owned_variant_discovery_excludes_user_custom_themes(self):
        from pixel_monochrome.auto_themer import installed_variant_dirs
        icons=self.home/'.local/share/icons'
        (icons/'Pixel-Monochrome').mkdir(parents=True)
        (icons/'Pixel-Monochrome-Circle').mkdir()
        (icons/'Pixel-Monochrome-UserCustom').mkdir()
        write_state({'managed_install':True,'icon_themes':['Pixel-Monochrome']})
        self.assertEqual([p.name for p in installed_variant_dirs()],['Pixel-Monochrome'])

    def test_uninstall_preserves_a_later_user_theme_selection(self):
        fake=FakeSettings({'icon-theme':'User-Changed-It'})
        write_state({'managed_install':True,'previous_icon_theme':'Original','icon_themes':['Pixel-Monochrome']})
        with patch('pixel_monochrome.release_install.settings',return_value=fake):uninstall()
        self.assertEqual(fake.values['icon-theme'],'User-Changed-It')


if __name__=='__main__':unittest.main()

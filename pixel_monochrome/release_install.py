# SPDX-License-Identifier: GPL-3.0-only
"""User-local installation and removal with remembered desktop settings."""
import argparse
import configparser
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

SERVICE = 'pixel-monochrome-watcher.service'
APP_ID = 'io.github.pixelmonochrome.Customize'
ROOT = Path(__file__).resolve().parent.parent


def locations():
    home = Path.home()
    from pixel_monochrome.shapes import CONFIG_DIR
    return {'program': home / '.local/share/pixel-monochrome/app',
            'cli': home / '.local/bin/pixel-monochrome',
            'service': home / '.config/systemd/user' / SERVICE,
            'launcher': home / '.local/share/applications' / f'{APP_ID}.desktop',
            'icon': home / '.local/share/icons/hicolor/scalable/apps' / f'{APP_ID}.svg',
            'state': CONFIG_DIR / 'install-state.json'}


def read_state():
    try:
        return json.loads(locations()['state'].read_text())
    except FileNotFoundError:
        return {}


def write_state(state):
    target = locations()['state']
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(state, indent=2) + '\n')
    temporary.replace(target)


def settings(schema):
    from gi.repository import Gio
    return Gio.Settings.new(schema)


def remember_settings(include_shell=False):
    state = read_state()
    interface = settings('org.gnome.desktop.interface')
    state.setdefault('previous_icon_theme', interface.get_string('icon-theme'))
    if include_shell:
        shell = settings('org.gnome.shell.extensions.user-theme')
        state.setdefault('previous_shell_theme', shell.get_string('name'))
        state['shell'] = True
    write_state(state)
    return state


def activate_icons():
    remember_settings()
    interface = settings('org.gnome.desktop.interface')
    if not interface.set_string('icon-theme', 'Pixel-Monochrome'):
        raise RuntimeError('GNOME did not accept the icon theme setting')
    from gi.repository import Gio
    Gio.Settings.sync()


def systemd_quote(value):
    text = str(value)
    if any(c in text for c in ('\n', '\r', '\0')):
        raise ValueError('Invalid service path')
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"').replace('%', '%%') + '"'


def service_text(root=ROOT):
    return ('[Unit]\nDescription=Pixel Monochrome wallpaper and app icon watcher\n'
            'After=graphical-session.target\nPartOf=graphical-session.target\n\n'
            '[Service]\nType=simple\n'
            f'WorkingDirectory={systemd_quote(root)}\n'
            f'ExecStart={systemd_quote(sys.executable)} -u -m pixel_monochrome.watcher\n'
            'Restart=on-failure\nRestartSec=3\nEnvironment=PYTHONUNBUFFERED=1\n\n'
            '[Install]\nWantedBy=default.target\n')


def install_service(root=ROOT):
    target = locations()['service']
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(service_text(root))
    subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
    subprocess.run(['systemctl', '--user', 'enable', '--now', SERVICE], check=True)
    state = read_state()
    state['service'] = True
    write_state(state)


def preflight():
    if sys.version_info < (3, 10):
        raise RuntimeError('Python 3.10 or newer is required')
    try:
        import gi
        import cairo
        import PIL
        gi.require_version('Gtk', '4.0')
        gi.require_version('Adw', '1')
        gi.require_version('Rsvg', '2.0')
        from gi.repository import Gtk, Adw, Gio, GdkPixbuf
        if (Gtk.get_major_version(), Gtk.get_minor_version()) < (4, 10):
            raise RuntimeError('GTK 4.10 or newer is required')
        if (Adw.get_major_version(), Adw.get_minor_version()) < (1, 4):
            raise RuntimeError('libadwaita 1.4 or newer is required')
        if not Gio.SettingsSchemaSource.get_default() or not Gio.SettingsSchemaSource.get_default().lookup('org.gnome.desktop.interface', True):
            raise RuntimeError('GNOME desktop settings schemas are required')
        loader = GdkPixbuf.PixbufLoader.new_with_type('svg')
        loader.write(b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>')
        loader.close()
    except Exception as exc:
        raise RuntimeError(f'Desktop dependency check failed: {exc}. See README: Dependencies.') from exc
    if not shutil.which('gtk-update-icon-cache'):
        raise RuntimeError('gtk-update-icon-cache is required. See README: Dependencies.')


def main(argv=None):
    parser = argparse.ArgumentParser(description='Install Pixel Monochrome for the current user')
    parser.add_argument('--no-activate', action='store_true', help='Install without changing the active icon theme')
    parser.add_argument('--no-service', action='store_true', help='Do not enable the background watcher')
    parser.add_argument('--with-shell', action='store_true', help='Also install experimental GNOME Shell styling')
    args = parser.parse_args(argv)
    preflight()
    paths = locations()
    state = read_state()
    # Do not silently replace a separately managed development installation.
    if (paths['cli'].exists() or paths['cli'].is_symlink()) and not state.get('managed_install'):
        raise RuntimeError('An existing Pixel Monochrome installation is present. Uninstall or migrate it before installing this release.')
    if not state.get('managed_install'):
        from pixel_monochrome.shapes import SUPPORTED_SHAPES
        for shape in list(SUPPORTED_SHAPES) + ['']:
            name = 'Pixel-Monochrome' + ('-' + '-'.join(p.capitalize() for p in shape.split('-')) if shape else '')
            if (Path.home() / '.local/share/icons' / name).exists():
                raise RuntimeError(f'Existing unmanaged theme {name}; back it up before installing this release.')
    if args.with_shell:
        from pixel_monochrome.shell import DEFAULT_SHELL_THEME_DIR
        if DEFAULT_SHELL_THEME_DIR.exists() and not state.get('shell'):
            raise RuntimeError('Existing unmanaged Shell theme; back it up before opting in.')
        from pixel_monochrome.shell.shell_builder import get_base_gnome_shell_css
        get_base_gnome_shell_css()  # Fail before changing anything if unavailable.
        settings('org.gnome.shell.extensions.user-theme')
    if state.get('service'):
        subprocess.run(['systemctl', '--user', 'stop', SERVICE], check=True)
        if args.no_service:
            subprocess.run(['systemctl', '--user', 'disable', SERVICE], check=True)
            state['service'] = False
            write_state(state)
    remember_settings(include_shell=args.with_shell)
    state = read_state()
    state.update(managed_install=True, version='0.1.0-beta.2')
    write_state(state)
    # Copy only runtime source, never local configs, artwork caches or backups.
    paths['program'].mkdir(parents=True, exist_ok=True)
    for part in ('pixel_monochrome', 'bin'):
        source = ROOT / part
        destination = paths['program'] / part
        if source.resolve() != destination.resolve():
            shutil.copytree(source, destination, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for name in ('LICENSE', 'THIRD_PARTY_NOTICES.md'):
        if (ROOT / name).is_file() and (ROOT / name).resolve() != (paths['program'] / name).resolve():
            shutil.copy2(ROOT / name, paths['program'] / name)
    from pixel_monochrome.shapes import CONFIG_FILE, set_active_shape
    if not CONFIG_FILE.exists():
        set_active_shape('pebble')
    paths['cli'].parent.mkdir(parents=True, exist_ok=True)
    if paths['cli'].is_symlink():
        paths['cli'].unlink()
    command = f'{shlex.quote(sys.executable)} {shlex.quote(str(paths["program"] / "bin/pixel-monochrome"))}'
    paths['cli'].write_text(f'#!/bin/sh\nexec {command} "$@"\n')
    paths['cli'].chmod(0o755)
    from pixel_monochrome.extractor import get_current_palette
    from pixel_monochrome.theme_builder import build_all_shape_variants
    from pixel_monochrome.auto_themer import auto_theme_system, sync_variants_from
    palette = get_current_palette()
    from pixel_monochrome.shapes import SUPPORTED_SHAPES
    state = read_state()
    state['icon_themes'] = ['Pixel-Monochrome'] + [
        'Pixel-Monochrome-' + '-'.join(part.capitalize() for part in key.split('-'))
        for key in SUPPORTED_SHAPES]
    write_state(state)
    themes = build_all_shape_variants(palette)
    state = read_state()
    state['icon_themes'] = [p.name for p in themes]
    write_state(state)
    active = Path.home() / '.local/share/icons/Pixel-Monochrome'
    auto_theme_system(active, palette=palette, shape='pebble' if not (active / '.shape').exists() else (active / '.shape').read_text().strip())
    sync_variants_from(active, palette)
    subprocess.run([sys.executable, str(paths['program'] / 'bin/pixel-monochrome'), '--install-customizer'], check=True)
    if not args.no_activate:
        activate_icons()
    if args.with_shell:
        from pixel_monochrome.shell import build_shell_theme, activate_shell_theme
        build_shell_theme(palette=palette)
        if not args.no_activate:
            activate_shell_theme()
    if not args.no_service:
        install_service(paths['program'])
    print('\nInstalled Pixel Monochrome. Open Customize Icons from the app grid.')
    print('CLI:', paths['cli'])
    if args.no_activate:
        print('Theme not activated. Run pixel-monochrome --activate when ready.')
    return 0


def restore_launcher_icons():
    from pixel_monochrome.auto_themer import ORIGINAL_ICON_KEY
    directory = Path.home() / '.local/share/applications'
    for desktop in directory.glob('*.desktop'):
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            parser.read(desktop, encoding='utf-8')
            original = parser['Desktop Entry'].get(ORIGINAL_ICON_KEY)
        except (OSError, KeyError, configparser.Error):
            continue
        if not original:
            continue
        replacement = original if Path(original).is_file() else desktop.stem
        output, main_entry = [], False
        for line in desktop.read_text().splitlines(keepends=True):
            if line.strip().startswith('['):
                main_entry = line.strip() == '[Desktop Entry]'
            if main_entry and line.startswith(ORIGINAL_ICON_KEY + '='):
                continue
            output.append(f'Icon={replacement}\n' if main_entry and line.startswith('Icon=') else line)
        desktop.write_text(''.join(output))


def uninstall(purge=False):
    paths = locations()
    state = read_state()
    if not state.get('managed_install'):
        raise RuntimeError('No managed release installation found; nothing removed.')
    if state.get('service'):
        subprocess.run(['systemctl', '--user', 'disable', '--now', SERVICE], check=True)
    interface = settings('org.gnome.desktop.interface')
    if interface.get_string('icon-theme') in state.get('icon_themes', []):
        interface.set_string('icon-theme', state.get('previous_icon_theme', 'Adwaita'))
    if state.get('shell'):
        shell = settings('org.gnome.shell.extensions.user-theme')
        if shell.get_string('name') == 'Pixel-Monochrome':
            shell.set_string('name', state.get('previous_shell_theme', ''))
        from pixel_monochrome.shell import DEFAULT_SHELL_THEME_DIR
        if DEFAULT_SHELL_THEME_DIR.exists():
            shutil.rmtree(DEFAULT_SHELL_THEME_DIR)
    from gi.repository import Gio
    Gio.Settings.sync()
    restore_launcher_icons()
    icons = Path.home() / '.local/share/icons'
    for name in state.get('icon_themes', []):
        if '/' in name or not name.startswith('Pixel-Monochrome'):
            raise RuntimeError('Invalid owned theme entry; refusing removal')
        target = icons / name
        if target.is_symlink():
            target.unlink()
        elif target.exists():
            shutil.rmtree(target)
    for key in ('cli', 'launcher', 'icon', 'service'):
        paths[key].unlink(missing_ok=True)
    if state.get('service'):
        subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
    if paths['program'].exists():
        shutil.rmtree(paths['program'])
    paths['state'].unlink(missing_ok=True)
    if purge:
        from pixel_monochrome.shapes import CONFIG_DIR
        shutil.rmtree(CONFIG_DIR)
    print('Uninstalled Pixel Monochrome. Previous desktop theme restored; preferences '
          + ('removed.' if purge else 'kept for a future reinstall.'))


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f'Installation failed: {exc}', file=sys.stderr)
        raise SystemExit(1)

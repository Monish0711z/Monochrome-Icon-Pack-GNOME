#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Smoke-test installation/removal using only a temporary user home."""
import os
from pathlib import Path
import json
import subprocess
import tempfile

root=Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory(prefix='pixel-release-home-') as tmp:
    home=Path(tmp)
    env=os.environ.copy()
    env.update(HOME=tmp,XDG_CONFIG_HOME=str(home/'.config'),XDG_DATA_HOME=str(home/'.local/share'),
               XDG_CACHE_HOME=str(home/'.cache'),GSETTINGS_BACKEND='memory')
    installed=subprocess.run(['/bin/bash',str(root/'install.sh'),'--no-activate','--no-service'],
                             env=env,capture_output=True,text=True,timeout=180)
    print('ISOLATED INSTALL:',installed.returncode)
    if installed.returncode:
        print(installed.stdout,installed.stderr)
        raise SystemExit(installed.returncode)
    cli=home/'.local/bin/pixel-monochrome'
    assert cli.is_file() and not cli.is_symlink()
    state=json.loads((home/'.config/pixel-monochrome/install-state.json').read_text())
    assert state['managed_install'] and len(state['icon_themes'])==8
    assert not (home/'.themes/Pixel-Monochrome').exists()
    result=subprocess.run([str(cli),'--version'],env=env,capture_output=True,text=True)
    print('INSTALLED CLI:',result.stdout.strip());assert result.returncode==0
    assert (home/'.local/share/applications/io.github.pixelmonochrome.Customize.desktop').is_file()
    result=subprocess.run([str(cli),'--uninstall','--purge'],env=env,capture_output=True,text=True,timeout=60)
    print('ISOLATED UNINSTALL:',result.returncode,result.stdout.strip())
    if result.returncode:print(result.stderr)
    assert result.returncode==0
    assert not cli.exists()
    assert not (home/'.local/share/pixel-monochrome/app').exists()
    assert not list((home/'.local/share/icons').glob('Pixel-Monochrome*'))
    assert not (home/'.config/pixel-monochrome').exists()
print('Fresh-user installation and removal passed. No real desktop settings were changed.')

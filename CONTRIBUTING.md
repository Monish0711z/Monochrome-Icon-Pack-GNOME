# Contributing

Thanks for taking a look! Bug reports, desktop testing, documentation, and small
visual refinements are just as welcome as code. If this is your first contribution,
pick one clear improvement and open an issue if you need help finding where it lives.

For a pull request, fork the repository, create a branch, make your change, and
describe what changed and how you checked it. For larger changes, open an issue
first so we can agree on the direction before you spend time implementing it.

## Finding your way around

| Area | Location |
| --- | --- |
| App glyphs and other icon contexts | `pixel_monochrome/glyphs/` |
| Shape geometry | `pixel_monochrome/shapes.py` |
| Wallpaper palette | `pixel_monochrome/extractor.py` |
| Native customizer | `pixel_monochrome/customizer.py` |
| App discovery and watching | `auto_themer.py`, `watcher.py` in `pixel_monochrome/` |
| Installer and uninstaller | `pixel_monochrome/release_install.py` |
| README galleries | `tools/render_readme_assets.py` |

## Development

Use a GNOME development environment with the dependencies in README. Work in a
separate profile or run the isolated smoke test; do not run the installer against
an important desktop configuration while developing.

Run `python3 -m unittest discover -s tests -t .` before submitting a change. For
installer changes also run `python3 tools/check_install.py`. Add a regression test
for behavioral fixes. Screenshots should use reproducible sample colors, not
personal wallpapers, account details or installed-application backups.

New/adapted artwork must include its exact source URL, upstream license, author
or project credit and a description of modifications in the asset inventory.
Do not label an inherited logo as original or assume a brand mark is GPL/CC0.
Keep runtime-generated themes, local configs, caches and backups out of Git.

Report bugs with GNOME/distribution version, install method, selected shape,
light/dark mode and relevant watcher log lines. Redact private paths or app data.

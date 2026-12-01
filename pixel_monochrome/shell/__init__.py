# SPDX-License-Identifier: GPL-3.0-only
"""
Pixel Monochrome GNOME Shell Theme package.
"""

from pixel_monochrome.shell.shell_builder import (
    DEFAULT_SHELL_THEME_DIR,
    ALT_SHELL_THEME_DIR,
    build_shell_theme,
    build_shell_css,
    recolor_shell_theme,
    is_shell_theme_active,
    notify_shell_theme,
    activate_shell_theme,
    revert_shell_theme,
    uninstall_shell_theme,
)

__all__ = [
    "DEFAULT_SHELL_THEME_DIR",
    "ALT_SHELL_THEME_DIR",
    "build_shell_theme",
    "build_shell_css",
    "recolor_shell_theme",
    "is_shell_theme_active",
    "notify_shell_theme",
    "activate_shell_theme",
    "revert_shell_theme",
    "uninstall_shell_theme",
]

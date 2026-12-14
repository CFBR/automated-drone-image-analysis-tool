"""The Linux AppImage packaging matches the frozen app it wraps.

The AppImage is assembled from dist/ADIAT by scripts/build_appimage.sh. These
checks keep the desktop entry, icon and script in step with the executable
name app.spec produces, so a rename cannot leave a launcher pointing at
nothing.
"""

import os

from PIL import Image

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
DESKTOP = os.path.join(REPO_ROOT, 'packaging', 'linux', 'adiat.desktop')
ICON = os.path.join(REPO_ROOT, 'packaging', 'linux', 'adiat.png')
SCRIPT = os.path.join(REPO_ROOT, 'scripts', 'build_appimage.sh')


def _read(path):
    with open(path, encoding='utf-8') as handle:
        return handle.read()


def test_the_launcher_runs_the_frozen_executable():
    desktop = _read(DESKTOP)
    assert 'Exec=ADIAT\n' in desktop
    assert 'Icon=adiat\n' in desktop
    with open(os.path.join(REPO_ROOT, 'app.spec'), encoding='utf-8') as handle:
        assert "name='ADIAT'" in handle.read()


def test_the_icon_is_a_256_pixel_png():
    with Image.open(ICON) as icon:
        assert icon.format == 'PNG'
        assert icon.size == (256, 256)


def test_the_script_wraps_the_pyinstaller_onedir_with_a_pinned_tool():
    script = _read(SCRIPT)
    assert 'src="dist/ADIAT"' in script
    assert 'sha256sum -c' in script
    assert '--appimage-extract-and-run' in script
    assert 'ADIAT-${ARCH}.AppImage' in script

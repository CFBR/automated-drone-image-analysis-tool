Automated Drone Image Analysis Tool
=============================

The Automated Drone Image Analysis Tool (ADIAT) provides a platform through with algorithm can be used to programmatically identify areas of interest in a set of image  The primary use case for this tool is to aid in the analysis of images taken by UAVs during Search and Rescue Operations.

This tool was developed by Texas Search and Rescue (TEXSAR) as an open source project for the SAR community.

For more information about this project or to download the Windows Installer, please visit: https://www.texsar.org/automated-drone-image-analysis-tool/

Features
--------

- Leverages Color Detection capabilities provided by OpenCV (https://opencv.org/)
- UI build on QT_ Framework (https://www.qt.io/)
 

Getting started
---------------

Dependencies are managed with uv (https://docs.astral.sh/uv/). Install uv, then
sync the environment from the checked-in lockfile::

    uv sync

uv creates ``.venv`` with a supported Python (3.12 or 3.13) and installs the
runtime dependencies. The Windows DirectML wheel and the CPU ONNX Runtime wheel
are selected by environment marker in ``pyproject.toml``, so the same command
works on Windows, macOS and Linux::

    uv run python app

Tests and lint::

    uv sync --group dev
    uv run pytest app/tests
    uv run flake8 app/

Windows and macOS installers are still built by PyInstaller from ``app.spec``;
Linux packaging is not part of a release yet.

UI Resources
--------------------------

In order to ease the development process, the Qt Creator project ``app.pro`` is
provided. You can open it to edit the UI files or to manage resources.
UI files and resources can be built like this

    uv run --group build python setup.py build_res

Note that this command is automatically run before running ``sdist`` and
``bdist_app`` commands.

Compiled application
--------------------

You can generate a *compiled* application so that end-users do not need to
install anything. You can tweak some settings on the ``app.spec`` file. It can
be generated like this

    uv sync --group build
    uv run --group build python setup.py bdist_app

Linux AppImage
--------------

On Linux the PyInstaller onedir can be wrapped into a single-file AppImage::

    uv sync --group build
    uv run --no-sync python setup.py bdist_app
    scripts/build_appimage.sh

The script downloads a pinned mkappimage if one is not already on the
machine, and writes ``dist/ADIAT-x86_64.AppImage``. The workflow in
``.github/workflows/linux-appimage.yml`` runs the same steps and uploads the
AppImage as a build artifact.

To bundle ExifTool, which thermal images need for their metadata, put the
``exiftool`` script from the ExifTool tarball in ``app/external/exiftool`` and
its ``lib`` folder in ``app/external/lib`` before building. The bundled script
still needs ``perl`` on the target machine; without a bundled copy ADIAT falls
back to ``exiftool`` on ``PATH``.
    
 User Contributions
--------------------

If you are interesting in contributing to this project by either enhancing an existing capability or adding new features/algorithms please reach out to us at charlie.grove@texsar.org

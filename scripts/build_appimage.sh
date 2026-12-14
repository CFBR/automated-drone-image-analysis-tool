#!/usr/bin/env bash
#
# Build a single-file AppImage from the PyInstaller onedir in dist/ADIAT.
#
#    uv sync --group build
#    uv run --no-sync python setup.py bdist_app
#    scripts/build_appimage.sh
#
# Set MKAPPIMAGE to an existing mkappimage binary to skip the download. Set
# ARCH only when packaging for a target other than the build machine's.
set -euo pipefail

repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$repo_root"

# mkappimage from go-appimage release 832, pinned by hash: the "continuous"
# AppImage/appimagetool asset is replaced in place, so it cannot be pinned.
MKAPPIMAGE_URL="https://github.com/probonopd/go-appimage/releases/download/832/mkappimage-823-x86_64.AppImage"
MKAPPIMAGE_SHA256="b802c910299520daf6daf607df8da4b0640dcabd58dc9228e3be0897fee2652d"

if [[ "$(uname -m)" == "x86_64" ]]; then
    ARCH="${ARCH:-x86_64}"
else
    ARCH="${ARCH:-}"
fi
if [[ "$ARCH" != "x86_64" ]]; then
    echo "Unsupported AppImage architecture: ${ARCH:-$(uname -m)} (only x86_64 is packaged)" >&2
    exit 1
fi

src="dist/ADIAT"
appdir="dist/ADIAT.AppDir"
output="dist/ADIAT-${ARCH}.AppImage"

if [[ ! -x "$src/ADIAT" ]]; then
    echo "dist/ADIAT/ADIAT is missing; run: uv run --group build python setup.py bdist_app" >&2
    exit 1
fi

rm -rf "$appdir"
mkdir -p "$appdir/usr/bin"
# The PyInstaller bootloader resolves _internal relative to its own path, so
# the whole onedir moves under usr/bin together.
cp -a "$src/." "$appdir/usr/bin/"

install -Dm644 packaging/linux/adiat.desktop "$appdir/adiat.desktop"
install -Dm644 packaging/linux/adiat.png "$appdir/adiat.png"
ln -sf adiat.png "$appdir/.DirIcon"

cat > "$appdir/AppRun" <<'APPRUN'
#!/bin/sh
HERE=$(dirname "$(readlink -f "$0")")
export PATH="$HERE/usr/bin:$PATH"
exec "$HERE/usr/bin/ADIAT" "$@"
APPRUN
chmod +x "$appdir/AppRun"

tool="${MKAPPIMAGE:-build/mkappimage-x86_64.AppImage}"
if [[ ! -x "$tool" ]]; then
    mkdir -p "$(dirname "$tool")"
    echo "Downloading mkappimage" >&2
    curl -fL --retry 3 -o "$tool" "$MKAPPIMAGE_URL"
    chmod +x "$tool"
fi
echo "$MKAPPIMAGE_SHA256  $tool" | sha256sum -c - >/dev/null

# --appimage-extract-and-run keeps this working on hosts without FUSE.
ARCH="$ARCH" "$tool" --appimage-extract-and-run --no-appstream "$appdir" "$output"
echo "Built $output"

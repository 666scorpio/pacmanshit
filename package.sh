#!/bin/sh
# Run from the project root on the target Linux architecture.
set -eu
cd "$(dirname "$0")"
mkdir -p build dist
work=$(mktemp -d build/release.XXXXXX)
export PYINSTALLER_CONFIG_DIR="$PWD/build/cache"
uv run --locked --group release python -m PyInstaller --noconfirm --log-level WARN \
    --exclude-module pkg_resources --onefile --name Pacman \
    --specpath "$work" --workpath "$work/work" \
    --distpath "$work/out" --add-data "$PWD/pacman/res/characters:pacman/res/characters" \
    --add-data "$PWD/pacman/res/themes:pacman/res/themes" \
    --add-data "$PWD/pacman/res/fonts:pacman/res/fonts" "$PWD/main.py"
cp config.test.json "$work/out/config.json"
cp PLAY.txt "$work/out/"
archive="Pacman-Linux-$(uname -m).zip"
(cd "$work/out" && zip -q "../$archive" Pacman config.json PLAY.txt)
mv "$work/$archive" "dist/$archive"
echo "Created dist/$archive"

#!/bin/sh
set -eu
cd "$(dirname "$0")"

uv run --locked --group release pyinstaller --onefile --name Pacman \
    --specpath build --log-level WARN --exclude-module pkg_resources \
    --add-data "$PWD/pacman/res/characters:pacman/res/characters" \
    --add-data "$PWD/pacman/res/themes:pacman/res/themes" \
    --add-data "$PWD/pacman/res/fonts:pacman/res/fonts" pac-man.py

cp config.test.json build/config.json
archive="dist/Pacman-Linux-$(uname -m).zip"
zip -qj -FS "$archive" dist/Pacman build/config.json PLAY.txt
echo "Created $archive"

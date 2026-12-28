#!/bin/sh
# ExifRename 起動用（macOS からダブルクリック）
cd "$(dirname "$0")/.." || exit 1
exec python3 entry_gui.py

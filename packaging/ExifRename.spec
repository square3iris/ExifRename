# -*- mode: python ; coding: utf-8 -*-
"""ExifRename の PyInstaller spec（onedir 形式）。"""

import os

APP_NAME = "ExifRename"
ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))  # リポジトリルート
SRC = os.path.join(ROOT, "source")

a = Analysis(
    [os.path.join(SRC, "entry_gui.py")],
    pathex=[SRC],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name=APP_NAME,
)

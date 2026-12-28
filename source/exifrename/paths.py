"""アプリのパス解決（ポータブル運用向け）。

設定・ログ・操作履歴は、配布アプリでは exe と同じフォルダ配下、
ソース実行では source/ フォルダ配下に作成する。
"""

from __future__ import annotations

import sys
from pathlib import Path


def is_frozen() -> bool:
    """PyInstaller などの frozen 環境かどうか。"""
    return bool(getattr(sys, "frozen", False))


def app_root() -> Path:
    """アプリの基準フォルダ（設定・ログをここ配下に作る）。"""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    # source/exifrename/paths.py -> source/
    return Path(__file__).resolve().parents[1]


def _ensure(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def config_dir() -> Path:
    return _ensure(app_root() / "config")


def lang_dir() -> Path:
    """外部言語 JSON（*.json）を置くフォルダ。"""
    return _ensure(config_dir() / "lang")


def logs_dir() -> Path:
    return _ensure(app_root() / "logs")


def operations_dir() -> Path:
    """リネーム操作履歴（undo 用）を保存するフォルダ。"""
    return _ensure(app_root() / "operations")

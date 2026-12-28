"""命名規則（パターン → ファイル名）。"""

from __future__ import annotations

from datetime import datetime

# 既定＋プリセット（GUI で切替）。値は strftime 形式。
# 例の 1 番目が既定で、現行 exiftool の "%Y-%m%d_%H%M%S" と同一。
PRESETS: list[tuple[str, str]] = [
    ("%Y-%m%d_%H%M%S", "2023-1231_235959"),
    ("%Y%m%d_%H%M%S", "20231231_235959"),
    ("%Y-%m-%d_%H%M%S", "2023-12-31_235959"),
    ("%Y-%m-%d %H.%M.%S", "2023-12-31 23.59.59"),
]

DEFAULT_PATTERN = PRESETS[0][0]

# ファイル名に使えない文字（Windows 基準）
_INVALID = set('\\/:*?"<>|')


def sanitize(name: str) -> str:
    return "".join("_" if c in _INVALID else c for c in name).strip()


def format_stem(dt: datetime, pattern: str) -> str | None:
    """日時とパターンから拡張子なしのファイル名を作る。失敗時は None。"""
    try:
        stem = dt.strftime(pattern)
    except (ValueError, TypeError):
        return None
    stem = sanitize(stem)
    return stem or None

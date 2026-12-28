"""対象ファイルの列挙。"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".heic", ".heif"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".3gp", ".3g2", ".avi", ".mkv", ".webm"}
SUPPORTED_EXT = IMAGE_EXT | VIDEO_EXT


def _add(path: Path, found: list[Path], seen: set[str]) -> None:
    if path.suffix.lower() not in SUPPORTED_EXT:
        return
    try:
        key = str(path.resolve()).casefold()
    except OSError:
        key = str(path).casefold()
    if key in seen:
        return
    seen.add(key)
    found.append(path)


def scan(paths: Sequence[str | Path], recursive: bool = True) -> list[Path]:
    """ファイル／フォルダの一覧から対象拡張子のファイルを集める。"""
    found: list[Path] = []
    seen: set[str] = set()
    for raw in paths:
        p = Path(raw)
        try:
            if p.is_dir():
                iterator: Iterable[Path] = p.rglob("*") if recursive else p.glob("*")
                for f in iterator:
                    try:
                        if f.is_file():
                            _add(f, found, seen)
                    except OSError:
                        continue
            elif p.is_file():
                _add(p, found, seen)
        except OSError:
            continue
    found.sort(key=lambda x: str(x).casefold())
    return found

"""exiftool 連携（読み取り専用）。

本アプリは exiftool を同梱しない。PATH 上の exiftool を検出して利用する。
日時は「exiftool が返した値そのまま」を使い、タイムゾーン変換はしない。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence

# exiftool の -d で出力を正規化してから Python 側で解釈する
DATE_FORMAT = "%Y:%m:%d %H:%M:%S"

# 出力サイズを抑えるため分割して呼ぶ
_BATCH = 500


def make_key(path: str | Path) -> str:
    """パス比較用のキー。

    exiftool は "Z:/a/b.JPG" のように区切り文字を / で返すことがあるため、
    区切り文字と大文字小文字の差を吸収して突き合わせる。
    """
    return os.path.normcase(os.path.normpath(str(path)))


@dataclass
class FileDates:
    path: Path
    datetime_original: datetime | None = None
    create_date: datetime | None = None
    file_modify: datetime | None = None
    # 動画の Keys:CreationDate。iPhone などは「撮影時の現地時刻」を
    # そのまま記録している（静止画の DateTimeOriginal に相当）。
    local_create_date: datetime | None = None


def _parse_date(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or value.startswith("0000"):
        return None
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except ValueError:
        pass
    # サブ秒などが付いている場合は先頭 19 文字で再挑戦
    try:
        return datetime.strptime(value[:19], DATE_FORMAT)
    except ValueError:
        return None


class ExifTool:
    """exiftool 実行のラッパー。"""

    def __init__(self, executable: str | None = None) -> None:
        self.exe = executable or shutil.which("exiftool")

    @property
    def available(self) -> bool:
        return bool(self.exe)

    def version(self) -> str | None:
        if not self.exe:
            return None
        try:
            proc = subprocess.run(
                [self.exe, "-ver"],
                capture_output=True,
                text=True,
                timeout=15,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if proc.returncode != 0:
            return None
        return proc.stdout.strip() or None

    def read_dates(self, files: Sequence[Path]) -> dict[str, FileDates]:
        """{ファイルパス文字列: FileDates} を返す。"""
        result: dict[str, FileDates] = {}
        if not self.available:
            return result
        files = list(files)
        for i in range(0, len(files), _BATCH):
            result.update(self._read_chunk(files[i : i + _BATCH]))
        return result

    def _read_chunk(self, files: Sequence[Path]) -> dict[str, FileDates]:
        if not files:
            return {}
        # パスはコマンドラインではなく標準入力（UTF-8 の引数ファイル）で渡す。
        # Windows ではコマンドライン引数が ANSI として解釈され、
        # 日本語フォルダ名を渡すと該当ファイルを開けなくなるため。
        args = [
            str(self.exe),
            "-j",  # JSON 出力
            "-q", "-q",  # 警告抑制
            "-d", DATE_FORMAT,
            "-charset", "filename=UTF8",
            "-utf8",
            "-DateTimeOriginal",
            "-CreateDate",
            "-Keys:CreationDate",
            "-FileModifyDate",
            "-@", "-",  # 引数リストを標準入力から読む
        ]
        payload = ("--\n" + "\n".join(str(p) for p in files) + "\n").encode("utf-8")
        try:
            proc = subprocess.run(
                args, input=payload, capture_output=True, timeout=300
            )
        except (OSError, subprocess.SubprocessError):
            return {}
        text = proc.stdout.decode("utf-8", errors="replace")
        if not text.strip():
            return {}
        try:
            records = json.loads(text)
        except ValueError:
            return {}
        out: dict[str, FileDates] = {}
        for rec in records:
            src = rec.get("SourceFile")
            if not src:
                continue
            out[make_key(src)] = FileDates(
                path=Path(src),
                datetime_original=_parse_date(rec.get("DateTimeOriginal")),
                create_date=_parse_date(rec.get("CreateDate")),
                file_modify=_parse_date(rec.get("FileModifyDate")),
                local_create_date=_parse_date(rec.get("CreationDate")),
            )
        return out

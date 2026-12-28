"""リネーム計画の作成・実行・取り消し（undo）。"""

from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Sequence

from .exiftool import ExifTool, FileDates, make_key
from .naming import format_stem
from .scanner import VIDEO_EXT

STATUS_OK = "ok"
STATUS_SAME = "same"
STATUS_SKIP = "skip_no_date"
STATUS_COLLISION = "collision"
STATUS_ERROR = "error"

# 動画の時刻の扱い
VIDEO_TIME_LOCAL = "local"  # ファイルに記録された撮影時の現地時刻（既定）
VIDEO_TIME_UTC = "utc"  # QuickTime の UTC 値をそのまま使う


@dataclass
class PlanItem:
    src: Path
    new_path: Path | None
    status: str
    reason: str = ""
    checked: bool = True
    # 動画の時刻が不確実（現地時刻の記録が無く UTC 値を使った）場合に True
    time_uncertain: bool = False

    @property
    def new_name(self) -> str:
        return self.new_path.name if self.new_path else ""

    @property
    def selectable(self) -> bool:
        return self.status in (STATUS_OK, STATUS_COLLISION)


def _key(path: Path) -> str:
    return str(path).casefold()


class Planner:
    """日付ソースとパターンからリネーム計画を組み立てる。"""

    def __init__(
        self,
        exiftool: ExifTool,
        pattern: str,
        date_source: str,
        video_time: str = VIDEO_TIME_LOCAL,
    ) -> None:
        self.exiftool = exiftool
        self.pattern = pattern
        self.date_source = date_source  # "file_modify" | "exif"
        self.video_time = video_time  # "local" | "utc"

    def build(self, files: Sequence[Path]) -> list[PlanItem]:
        dates = self.exiftool.read_dates(files) if self.exiftool.available else {}
        used: set[str] = set()
        return [self._plan_one(src, dates.get(make_key(src)), used) for src in files]

    def _pick_dt(self, src: Path, fd: FileDates | None) -> tuple[datetime | None, bool]:
        """(使う日時, 時刻が不確実か) を返す。"""
        if fd is None:
            return None, False
        if self.date_source != "exif":
            return fd.file_modify, False
        if src.suffix.lower() in VIDEO_EXT:
            # 動画: 既定は「撮影時の現地時刻」（Keys:CreationDate）
            if self.video_time == VIDEO_TIME_UTC:
                return fd.create_date, False
            if fd.local_create_date is not None:
                return fd.local_create_date, False
            # 現地時刻の記録が無い動画は UTC 値しか無く、撮影地の時刻とずれる
            return fd.create_date, fd.create_date is not None
        # 静止画: EXIF の撮影日時（無ければ作成日時）
        return fd.datetime_original or fd.create_date, False

    def _plan_one(
        self, src: Path, fd: FileDates | None, used: set[str]
    ) -> PlanItem:
        dt, uncertain = self._pick_dt(src, fd)
        if dt is None:
            return PlanItem(src, None, STATUS_SKIP, checked=False)
        stem = format_stem(dt, self.pattern)
        if not stem:
            return PlanItem(
                src, None, STATUS_ERROR, "invalid pattern", checked=False
            )

        candidate = src.parent / f"{stem}{src.suffix}"
        if candidate == src:
            used.add(_key(src))
            return PlanItem(src, None, STATUS_SAME, checked=False, time_uncertain=uncertain)

        final = candidate
        status = STATUS_OK
        n = 0
        while self._taken(final, used, src):
            n += 1
            final = src.parent / f"{stem}-{n}{src.suffix}"
            status = STATUS_COLLISION
        if final == src:
            # 重複回避の結果が元の名前と同じ＝変更不要
            used.add(_key(src))
            return PlanItem(src, None, STATUS_SAME, checked=False, time_uncertain=uncertain)
        used.add(_key(final))
        return PlanItem(src, final, status, time_uncertain=uncertain)

    @staticmethod
    def _taken(target: Path, used: set[str], src: Path) -> bool:
        if _key(target) in used:
            return True
        if target != src and target.exists():
            return True
        return False


def execute(items: Sequence[PlanItem], op_dir: Path) -> tuple[int, Path | None]:
    """選択された項目を実際にリネームする。

    いったん一時名へ退避してから最終名へ移動することで、
    A→B, B→A のような入れ替え衝突も安全に処理する。
    戻り値: (成功件数, 履歴ファイルのパス)
    """
    targets = [it for it in items if it.checked and it.selectable and it.new_path]
    if not targets:
        return 0, None

    temps: list[tuple[Path, PlanItem]] = []
    try:
        for it in targets:
            tmp = it.src.with_name(f".exifrename_tmp_{uuid.uuid4().hex}{it.src.suffix}")
            os.replace(it.src, tmp)
            temps.append((tmp, it))
    except OSError:
        # 一時名へ移せた分は元に戻す
        for tmp, it in temps:
            try:
                os.replace(tmp, it.src)
            except OSError:
                pass
        raise

    records: list[dict[str, str]] = []
    for tmp, it in temps:
        try:
            os.replace(tmp, it.new_path)
            records.append({"src": str(it.src), "dst": str(it.new_path)})
        except OSError:
            try:
                os.replace(tmp, it.src)
            except OSError:
                pass

    op_file = _save_op(op_dir, records) if records else None
    return len(records), op_file


def _save_op(op_dir: Path, records: list[dict[str, str]]) -> Path:
    op_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = op_dir / f"{stamp}_{uuid.uuid4().hex[:6]}.json"
    data = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "files": records,
    }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def list_ops(op_dir: Path) -> list[Path]:
    op_dir.mkdir(parents=True, exist_ok=True)
    return sorted(op_dir.glob("*.json"))


def undo_latest(op_dir: Path) -> int:
    """最新の操作を元に戻す。戻り値: 復元できた件数。"""
    ops = list_ops(op_dir)
    if not ops:
        return 0
    path = ops[-1]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    restored = 0
    for rec in reversed(data.get("files", [])):
        dst = Path(rec.get("dst", ""))
        src = Path(rec.get("src", ""))
        if dst.exists() and not src.exists():
            try:
                os.replace(dst, src)
                restored += 1
            except OSError:
                pass
    try:
        path.unlink()
    except OSError:
        pass
    return restored


@dataclass
class Plan:
    items: list[PlanItem] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.items)

    @property
    def ok_count(self) -> int:
        return sum(1 for it in self.items if it.selectable)

    @property
    def skip_count(self) -> int:
        return sum(1 for it in self.items if it.status == STATUS_SKIP)

    @property
    def uncertain_count(self) -> int:
        """時刻が不確実（現地時刻の記録が無い動画など）で実行対象の件数。"""
        return sum(
            1 for it in self.items if it.time_uncertain and it.checked and it.selectable
        )

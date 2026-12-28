"""設定の読み書き（JSON）。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .paths import config_dir

DEFAULTS: dict[str, Any] = {
    "language": "ja",
    # "file_modify" = ファイル更新日時 / "exif" = EXIF 撮影日時
    "date_source": "file_modify",
    # "local" = 動画は撮影時の現地時刻（Keys:CreationDate） / "utc" = QuickTime の UTC 値
    "video_time_source": "local",
    "naming_pattern": "%Y-%m%d_%H%M%S",
    "recursive": True,
    "last_dir": "",
    "window_w": 1040,
    "window_h": 660,
}


class Config:
    """config/config.json を読み書きする薄いラッパー。"""

    def __init__(self) -> None:
        self._path = config_dir() / "config.json"
        self.data: dict[str, Any] = dict(DEFAULTS)
        self.load()

    @property
    def path(self) -> Path:
        return self._path

    def load(self) -> None:
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                # 未知キーは無視し、既知キーだけ既定値に上書きする
                for key, value in raw.items():
                    self.data[key] = value
        except (OSError, ValueError):
            # まだ無い / 壊れている場合は既定値のまま
            pass

    def save(self) -> None:
        try:
            self._path.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, DEFAULTS.get(key, default))

    def set(self, key: str, value: Any) -> None:
        self.data[key] = value

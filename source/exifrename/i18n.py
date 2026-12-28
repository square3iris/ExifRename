"""多言語対応（JA / EN を内蔵、外部 JSON で言語を追加できる）。

config/lang/ に <code>.json を置くと自動検出される。
部分翻訳で OK（未定義キーは 英語 → 日本語 の順にフォールバック）。
"""

from __future__ import annotations

import json
from pathlib import Path

from .paths import lang_dir

_BUILTIN: dict[str, dict] = {
    "ja": {
        "label": "日本語 (JA)",
        "words": {
            "app.title": "ExifRename",
            "menu.language": "言語",
            "btn.add_files": "ファイル追加",
            "btn.add_folder": "フォルダ追加",
            "btn.clear": "クリア",
            "tip.reload": "追加済みのフォルダを読み込み直して一覧を更新します",
            "btn.preview": "更新",
            "btn.execute": "実行",
            "btn.undo": "元に戻す",
            "btn.open_folder": "フォルダを開く",
            "btn.diagnose": "EXIF設定診断",
            "chk.recursive": "サブフォルダも処理する",
            "label.date_source": "日付ソース",
            "date.file_modify": "ファイル更新日時",
            "date.exif": "EXIF 撮影日時",
            "label.video_time": "動画の時刻",
            "video_time.local": "撮影時の現地時刻",
            "video_time.utc": "UTC（動画のみ）",
            "tip.video_time": (
                "動画（MOV/MP4）の時刻の取り出し方です。\n"
                "iPhone などの動画には撮影時の現地時刻（オフセット付き）が記録されています。"
                "通常は「撮影時の現地時刻」を使ってください。"
            ),
            "note.video_local": (
                "動画は「撮影時の現地時刻」（ファイルに記録された値）を使用します。"
                "記録が無い動画は UTC 値を使うため、静止画と時刻がずれる場合があります。"
            ),
            "note.video_utc": (
                "動画は UTC 値を使用します（実行するPCのタイムゾーンには依存しません）。"
                "日本で撮影した動画は静止画より 9 時間前になります。"
            ),
            "label.naming": "命名パターン",
            "naming.custom": "カスタム",
            "naming.custom_hint": "例: %Y-%m%d_%H%M%S",
            "col.target": "対象",
            "col.before": "変更前",
            "col.after": "変更後",
            "col.status": "状態",
            "status.ok": "リネーム",
            "status.same": "変更なし",
            "status.skip_no_date": "対象外（日時なし）",
            "status.collision": "重複回避",
            "status.error": "エラー",
            "status.uncertain": "時刻要確認",
            "summary.idle": "フォルダまたはファイルを追加してください。",
            "summary.scanning": "スキャン中...",
            "summary.scanned": "対象 {total} 件 ／ リネーム {ok} 件 ／ 対象外 {skip} 件",
            "summary.none": "リネーム対象がありません。",
            "msg.done_renamed": "{n} 件をリネームしました。",
            "msg.undo_done": "{n} 件を元に戻しました。",
            "msg.undo_none": "元に戻せる操作がありません。",
            "msg.exec_confirm": "{n} 件をリネームします。よろしいですか？",
            "msg.exec_confirm_uncertain": (
                "このうち {u} 件は動画の時刻が不確実です（現地時刻の記録が無く UTC 値を使用）。"
            ),
            "msg.no_folder": "フォルダまたはファイルを追加してください。",
            "msg.scan_failed": "スキャンに失敗しました: {err}",
            "dialog.add_folder": "フォルダを選択",
            "dialog.add_files": "ファイルを選択",
            "exiftool.missing.title": "exiftool が見つかりません",
            "exiftool.missing.body": (
                "本アプリは exiftool を利用します（同梱していません）。\n"
                "インストールして PATH を通してから再起動してください。\n\n"
                "・Windows: exiftool.org から Windows 版を入手し、exiftool(-k).exe を "
                "exiftool.exe にリネームして PATH の通ったフォルダへ\n"
                "・macOS:  brew install exiftool\n"
                "・Linux:  sudo apt install libimage-exiftool-perl"
            ),
            "exiftool.found": "exiftool {ver} を検出しました。",
            "diag.title": "EXIF設定診断",
            "diag.ok.body": (
                "exiftool は利用できます（判定: OK）\n\n"
                "バージョン: {ver}\n"
                "パス: {path}\n\n"
                "EXIF 撮影日時を使ったリネームが可能です。"
            ),
            "diag.ng.body": (
                "exiftool が見つかりません（判定: NG）\n\n"
                "この状態では EXIF 撮影日時を読み取れません"
                "（ファイル更新日時でのリネームは可能です）。\n"
                "インストールして PATH を通したあと、もう一度この診断を実行してください。\n\n"
                "・Windows: exiftool.org から Windows 版を入手し、exiftool(-k).exe を "
                "exiftool.exe にリネームして PATH の通ったフォルダへ\n"
                "・macOS:  brew install exiftool\n"
                "・Linux:  sudo apt install libimage-exiftool-perl"
            ),
        },
    },
    "en": {
        "label": "English (EN)",
        "words": {
            "app.title": "ExifRename",
            "menu.language": "Language",
            "btn.add_files": "Add files",
            "btn.add_folder": "Add folder",
            "btn.clear": "Clear",
            "tip.reload": "Reload the added folders and refresh the list",
            "btn.preview": "Reload",
            "btn.execute": "Rename",
            "btn.undo": "Undo",
            "btn.open_folder": "Open folder",
            "btn.diagnose": "Check EXIF setup",
            "chk.recursive": "Process subfolders",
            "label.date_source": "Date source",
            "date.file_modify": "File modified date",
            "date.exif": "EXIF taken date",
            "label.video_time": "Video time",
            "video_time.local": "Local time of shooting",
            "video_time.utc": "UTC (video only)",
            "tip.video_time": (
                "How the time of videos (MOV/MP4) is read.\n"
                "Videos from iPhone and similar record the local time of shooting "
                "(with a UTC offset). Usually keep \"Local time of shooting\"."
            ),
            "note.video_local": (
                "Videos use the local time of shooting recorded in the file. "
                "If that record is missing, the UTC value is used and the time may "
                "differ from still images."
            ),
            "note.video_utc": (
                "Videos use the UTC value (it does not depend on the time zone of the "
                "PC you run this on). Videos shot in Japan will be 9 hours earlier."
            ),
            "label.naming": "Naming pattern",
            "naming.custom": "Custom",
            "naming.custom_hint": "e.g. %Y-%m%d_%H%M%S",
            "col.target": "Target",
            "col.before": "Before",
            "col.after": "After",
            "col.status": "Status",
            "status.ok": "Rename",
            "status.same": "No change",
            "status.skip_no_date": "Skipped (no date)",
            "status.collision": "Dedup",
            "status.error": "Error",
            "status.uncertain": "check time",
            "summary.idle": "Add a folder or files to start.",
            "summary.scanning": "Scanning...",
            "summary.scanned": "{total} files ／ rename {ok} ／ skipped {skip}",
            "summary.none": "Nothing to rename.",
            "msg.done_renamed": "Renamed {n} file(s).",
            "msg.undo_done": "Restored {n} file(s).",
            "msg.undo_none": "Nothing to undo.",
            "msg.exec_confirm": "Rename {n} file(s). Are you sure?",
            "msg.exec_confirm_uncertain": (
                "Of these, {u} video(s) have an uncertain time "
                "(no local time recorded, so the UTC value is used)."
            ),
            "msg.no_folder": "Add a folder or files first.",
            "msg.scan_failed": "Scan failed: {err}",
            "dialog.add_folder": "Choose a folder",
            "dialog.add_files": "Choose files",
            "exiftool.missing.title": "exiftool not found",
            "exiftool.missing.body": (
                "This app uses exiftool (not bundled).\n"
                "Install it, put it on your PATH, then restart the app.\n\n"
                "・Windows: get the Windows build from exiftool.org, rename "
                "exiftool(-k).exe to exiftool.exe and place it on your PATH\n"
                "・macOS:  brew install exiftool\n"
                "・Linux:  sudo apt install libimage-exiftool-perl"
            ),
            "exiftool.found": "Found exiftool {ver}.",
            "diag.title": "EXIF setup check",
            "diag.ok.body": (
                "exiftool is available (result: OK)\n\n"
                "Version: {ver}\n"
                "Path: {path}\n\n"
                "Renaming by EXIF taken date is available."
            ),
            "diag.ng.body": (
                "exiftool not found (result: NG)\n\n"
                "EXIF taken date cannot be read in this state "
                "(renaming by file modified date still works).\n"
                "Install it, put it on your PATH, then run this check again.\n\n"
                "・Windows: get the Windows build from exiftool.org, rename "
                "exiftool(-k).exe to exiftool.exe and place it on your PATH\n"
                "・macOS:  brew install exiftool\n"
                "・Linux:  sudo apt install libimage-exiftool-perl"
            ),
        },
    },
}


class I18n:
    """翻訳の解決と外部言語の読み込み。"""

    def __init__(self, language: str = "ja") -> None:
        self._langs: dict[str, dict] = {}
        for code, data in _BUILTIN.items():
            self._langs[code] = {
                "label": data["label"],
                "words": dict(data["words"]),
            }
        self._load_external()
        self.lang = language if language in self._langs else "ja"

    def _load_external(self) -> None:
        """config/lang/*.json を取り込む（ファイル名＝言語コード）。"""
        try:
            files = sorted(lang_dir().glob("*.json"))
        except OSError:
            return
        for path in files:
            code = path.stem
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(raw, dict):
                continue
            words = raw.get("words", {})
            if not isinstance(words, dict):
                words = {}
            entry = self._langs.setdefault(code, {"label": code, "words": {}})
            entry["label"] = raw.get("label", entry.get("label", code))
            entry["words"].update({str(k): str(v) for k, v in words.items()})

    @property
    def languages(self) -> list[tuple[str, str]]:
        """(code, label) の一覧。"""
        return sorted((code, d["label"]) for code, d in self._langs.items())

    def t(self, key: str, **kwargs) -> str:
        words = self._langs[self.lang]["words"]
        text = words.get(key)
        if text is None:
            text = self._langs["en"]["words"].get(key)
        if text is None:
            return key
        if kwargs:
            try:
                return text.format(**kwargs)
            except (KeyError, IndexError):
                return text
        return text

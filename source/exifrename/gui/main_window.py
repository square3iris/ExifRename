"""メインウィンドウ（PySide6）。"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import (
    QAbstractTableModel,
    QModelIndex,
    Qt,
    QThread,
    Signal,
)
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from .. import __app_name__, __version__
from ..config import Config
from ..exiftool import ExifTool
from ..i18n import I18n
from ..naming import DEFAULT_PATTERN, PRESETS
from ..paths import operations_dir
from ..renamer import (
    STATUS_COLLISION,
    STATUS_ERROR,
    STATUS_OK,
    STATUS_SAME,
    STATUS_SKIP,
    VIDEO_TIME_LOCAL,
    VIDEO_TIME_UTC,
    Plan,
    PlanItem,
    Planner,
    execute,
    undo_latest,
)
from ..scanner import scan

_STATUS_KEYS = {
    STATUS_OK: "status.ok",
    STATUS_SAME: "status.same",
    STATUS_SKIP: "status.skip_no_date",
    STATUS_COLLISION: "status.collision",
    STATUS_ERROR: "status.error",
}


class ScanWorker(QThread):
    """スキャン＋計画作成をバックグラウンドで行う（UI をブロックしない）。"""

    done = Signal(list)
    failed = Signal(str)

    def __init__(
        self, paths, recursive, exiftool, pattern, date_source, video_time, parent=None
    ):
        super().__init__(parent)
        self.paths = list(paths)
        self.recursive = recursive
        self.exiftool = exiftool
        self.pattern = pattern
        self.date_source = date_source
        self.video_time = video_time

    def run(self) -> None:
        try:
            files = scan(self.paths, self.recursive)
            planner = Planner(
                self.exiftool, self.pattern, self.date_source, self.video_time
            )
            self.done.emit(planner.build(files))
        except Exception as exc:  # noqa: BLE001 - ワーカー境界で UI へ通知
            self.failed.emit(f"{type(exc).__name__}: {exc}")


class PlanModel(QAbstractTableModel):
    HEADERS = ("col.target", "col.before", "col.after", "col.status")

    def __init__(self, i18n: I18n) -> None:
        super().__init__()
        self.i18n = i18n
        self.items: list[PlanItem] = []

    def set_items(self, items: list[PlanItem]) -> None:
        self.beginResetModel()
        self.items = items
        self.endResetModel()

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.items)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self.HEADERS)

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.i18n.t(self.HEADERS[section])
        return None

    def data(self, index: QModelIndex, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        item = self.items[index.row()]
        col = index.column()
        if role == Qt.CheckStateRole and col == 0:
            if not item.selectable:
                return None
            return Qt.Checked if item.checked else Qt.Unchecked
        if role == Qt.DisplayRole:
            if col == 0:
                return item.src.name
            if col == 1:
                return str(item.src)
            if col == 2:
                # リネームしない場合は、結果が分かるよう状態をここにも表示する
                return item.new_name or self.i18n.t(
                    _STATUS_KEYS.get(item.status, "status.error")
                )
            if col == 3:
                return self._status_text(item)
        if role == Qt.ToolTipRole:
            return str(item.src)
        return None

    def _status_text(self, item: PlanItem) -> str:
        text = self.i18n.t(_STATUS_KEYS.get(item.status, "status.error"))
        if item.time_uncertain:
            # 時刻が不確実な動画（現地時刻の記録が無い）は目立たせる
            text = f"{text}（{self.i18n.t('status.uncertain')}）"
        return text

    def flags(self, index: QModelIndex):
        flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable
        if index.column() == 0 and self.items[index.row()].selectable:
            flags |= Qt.ItemIsUserCheckable
        return flags

    def setData(self, index: QModelIndex, value, role=Qt.CheckStateRole) -> bool:
        if role == Qt.CheckStateRole and index.column() == 0:
            self.items[index.row()].checked = value == Qt.Checked
            self.dataChanged.emit(index, index, [role])
            return True
        return False

    def refresh_headers(self) -> None:
        self.headerDataChanged.emit(Qt.Horizontal, 0, len(self.HEADERS) - 1)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.config = Config()
        self.i18n = I18n(self.config.get("language", "ja"))
        self.exiftool = ExifTool()
        self.paths: list[str] = []
        self.worker: ScanWorker | None = None
        self.plan = Plan()
        self._building = False

        self._build_ui()
        self._retranslate()
        self._check_exiftool()
        self.resize(
            int(self.config.get("window_w", 1040)),
            int(self.config.get("window_h", 680)),
        )

    # ---- UI 構築 -------------------------------------------------------
    def _build_ui(self) -> None:
        central = QWidget(self)
        root = QVBoxLayout(central)
        root.setSpacing(8)

        self.banner = QLabel()
        self.banner.setWordWrap(True)
        self.banner.setStyleSheet(
            "background:#fff3cd;border:1px solid #ffe69c;padding:8px;border-radius:4px;"
        )
        self.banner.hide()
        root.addWidget(self.banner)

        # --- ファイル操作行 ---
        row1 = QHBoxLayout()
        self.btn_add_files = QPushButton()
        self.btn_add_files.clicked.connect(self._add_files)
        self.btn_add_folder = QPushButton()
        self.btn_add_folder.clicked.connect(self._add_folder)
        self.btn_clear = QPushButton()
        self.btn_clear.clicked.connect(self._clear_paths)
        self.btn_diagnose = QPushButton()
        self.btn_diagnose.clicked.connect(self._diagnose)
        self.chk_recursive = QCheckBox()
        self.chk_recursive.setChecked(bool(self.config.get("recursive", True)))
        self.chk_recursive.toggled.connect(self._on_settings_changed)
        row1.addWidget(self.btn_add_files)
        row1.addWidget(self.btn_add_folder)
        row1.addWidget(self.btn_clear)
        row1.addSpacing(12)
        row1.addWidget(self.chk_recursive)
        row1.addStretch(1)
        self.lbl_lang = QLabel()
        self.cmb_lang = QComboBox()
        self.cmb_lang.setMinimumWidth(140)
        self.cmb_lang.currentIndexChanged.connect(self._on_lang_combo_changed)
        row1.addWidget(self.lbl_lang)
        row1.addWidget(self.cmb_lang)
        row1.addWidget(self.btn_diagnose)
        root.addLayout(row1)

        # --- 設定行 ---
        settings = QFrame()
        settings.setFrameShape(QFrame.StyledPanel)
        srow = QHBoxLayout(settings)
        srow.setContentsMargins(10, 8, 10, 8)

        self.lbl_date_source = QLabel()
        self.rb_file = QRadioButton()
        self.rb_exif = QRadioButton()
        self._date_group = QButtonGroup(self)
        self._date_group.addButton(self.rb_file)
        self._date_group.addButton(self.rb_exif)
        self.rb_file.toggled.connect(self._on_settings_changed)
        srow.addWidget(self.lbl_date_source)
        srow.addWidget(self.rb_file)
        srow.addWidget(self.rb_exif)
        srow.addSpacing(20)

        self.lbl_naming = QLabel()
        self.cmb_pattern = QComboBox()
        self.cmb_pattern.setMinimumWidth(200)
        self.cmb_pattern.currentIndexChanged.connect(self._on_preset_changed)
        self.edit_pattern = QLineEdit()
        self.edit_pattern.setMinimumWidth(180)
        self.edit_pattern.textEdited.connect(self._on_pattern_edited)
        srow.addWidget(self.lbl_naming)
        srow.addWidget(self.cmb_pattern)
        srow.addWidget(self.edit_pattern)
        srow.addSpacing(20)
        self.lbl_video_time = QLabel()
        self.cmb_video_time = QComboBox()
        self.cmb_video_time.setMinimumWidth(170)
        self.cmb_video_time.currentIndexChanged.connect(self._on_settings_changed)
        srow.addWidget(self.lbl_video_time)
        srow.addWidget(self.cmb_video_time)
        srow.addStretch(1)
        root.addWidget(settings)

        # --- 動画の時刻に関する注意書き（EXIF 撮影日時モードのときだけ） ---
        self.lbl_note = QLabel()
        self.lbl_note.setWordWrap(True)
        self.lbl_note.setStyleSheet("color:#8a6d3b;padding:0 4px;")
        self.lbl_note.hide()
        root.addWidget(self.lbl_note)

        # --- プレビュー ---
        row3 = QHBoxLayout()
        self.btn_preview = QPushButton()
        self.btn_preview.setMinimumHeight(30)
        self.btn_preview.clicked.connect(self._preview)
        row3.addWidget(self.btn_preview)
        row3.addStretch(1)
        root.addLayout(row3)

        # --- テーブル ---
        self.table = QTableView()
        self.model = PlanModel(self.i18n)
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QTableView.SelectRows)
        self.table.setEditTriggers(QTableView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 260)
        self.table.setColumnWidth(3, 190)
        root.addWidget(self.table, 1)

        # --- 下部 ---
        bottom = QHBoxLayout()
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)  # 不定（処理中インジケータ）
        self.progress.setTextVisible(False)
        self.progress.setFixedWidth(160)
        self.progress.hide()
        bottom.addWidget(self.progress)
        self.lbl_summary = QLabel()
        bottom.addWidget(self.lbl_summary, 1)
        self.btn_undo = QPushButton()
        self.btn_undo.clicked.connect(self._undo)
        self.btn_execute = QPushButton()
        self.btn_execute.setMinimumHeight(30)
        self.btn_execute.clicked.connect(self._execute)
        self.btn_execute.setEnabled(False)
        bottom.addWidget(self.btn_undo)
        bottom.addWidget(self.btn_execute)
        root.addLayout(bottom)

        self.setCentralWidget(central)

        # 初期値の反映（シグナルは _building で抑止）
        self._populate_lang_combo()
        self._populate_date_radios()
        self._populate_pattern_combo()
        self._populate_video_time_combo()

    # ---- コンボ／ラジオの再構築 ---------------------------------------
    def _populate_lang_combo(self) -> None:
        self._building = True
        self.cmb_lang.clear()
        for code, label in self.i18n.languages:
            self.cmb_lang.addItem(label, code)
        idx = self.cmb_lang.findData(self.i18n.lang)
        self.cmb_lang.setCurrentIndex(idx if idx >= 0 else 0)
        self._building = False

    def _populate_date_radios(self) -> None:
        self._building = True
        source = self.config.get("date_source", "file_modify")
        if source == "exif":
            self.rb_exif.setChecked(True)
        else:
            self.rb_file.setChecked(True)
        self._building = False

    def _populate_pattern_combo(self) -> None:
        self._building = True
        current = self.config.get("naming_pattern", DEFAULT_PATTERN)
        self.cmb_pattern.clear()
        for pattern, sample in PRESETS:
            self.cmb_pattern.addItem(sample, pattern)
            self.cmb_pattern.setItemData(
                self.cmb_pattern.count() - 1, f"{sample}\n{pattern}", Qt.ToolTipRole
            )
        self.cmb_pattern.addItem(self.i18n.t("naming.custom"), None)
        idx = self.cmb_pattern.findData(current)
        if idx >= 0:
            self.cmb_pattern.setCurrentIndex(idx)
            self.edit_pattern.setText(current)
        else:
            self.cmb_pattern.setCurrentIndex(self.cmb_pattern.count() - 1)
            self.edit_pattern.setText(current)
        self._building = False
        self._update_pattern_edit_visibility()

    def _update_pattern_edit_visibility(self) -> None:
        is_custom = self.cmb_pattern.currentData() is None
        self.edit_pattern.setVisible(is_custom)

    def _populate_video_time_combo(self) -> None:
        self._building = True
        current = self.config.get("video_time_source", VIDEO_TIME_LOCAL)
        self.cmb_video_time.clear()
        self.cmb_video_time.addItem(self.i18n.t("video_time.local"), VIDEO_TIME_LOCAL)
        self.cmb_video_time.addItem(self.i18n.t("video_time.utc"), VIDEO_TIME_UTC)
        idx = self.cmb_video_time.findData(current)
        self.cmb_video_time.setCurrentIndex(idx if idx >= 0 else 0)
        self._building = False

    def _update_video_note(self) -> None:
        """動画の時刻の設定と注意書きを、日付ソースに合わせて更新する。"""
        is_exif = self.rb_exif.isChecked()
        self.lbl_video_time.setEnabled(is_exif)
        self.cmb_video_time.setEnabled(is_exif)
        if not is_exif:
            self.lbl_note.hide()
            return
        key = (
            "note.video_utc"
            if self._current_video_time() == VIDEO_TIME_UTC
            else "note.video_local"
        )
        self.lbl_note.setText(f"※ {self.i18n.t(key)}")
        self.lbl_note.show()

    def _retranslate(self) -> None:
        self.setWindowTitle(f"{__app_name__} v{__version__}")
        self.lbl_lang.setText(self.i18n.t("menu.language"))
        self.btn_add_files.setText(self.i18n.t("btn.add_files"))
        self.btn_add_folder.setText(self.i18n.t("btn.add_folder"))
        self.btn_clear.setText(self.i18n.t("btn.clear"))
        self.btn_diagnose.setText(self.i18n.t("btn.diagnose"))
        self.btn_preview.setToolTip(self.i18n.t("tip.reload"))
        self.chk_recursive.setText(self.i18n.t("chk.recursive"))
        self.lbl_date_source.setText(self.i18n.t("label.date_source"))
        self.rb_file.setText(self.i18n.t("date.file_modify"))
        self.rb_exif.setText(self.i18n.t("date.exif"))
        self.lbl_video_time.setText(self.i18n.t("label.video_time"))
        self.lbl_video_time.setToolTip(self.i18n.t("tip.video_time"))
        self.cmb_video_time.setToolTip(self.i18n.t("tip.video_time"))
        self._update_video_note()
        self.lbl_naming.setText(self.i18n.t("label.naming"))
        self.btn_preview.setText(self.i18n.t("btn.preview"))
        self.btn_execute.setText(self.i18n.t("btn.execute"))
        self.btn_undo.setText(self.i18n.t("btn.undo"))
        self.edit_pattern.setPlaceholderText(self.i18n.t("naming.custom_hint"))
        self.model.refresh_headers()
        if not self.plan.items:
            self.lbl_summary.setText(self.i18n.t("summary.idle"))

    # ---- exiftool チェック ---------------------------------------------
    def _check_exiftool(self) -> None:
        if self.exiftool.available:
            version = self.exiftool.version() or "?"
            self.banner.hide()
            self.btn_preview.setEnabled(True)
            self.lbl_summary.setText(self.i18n.t("exiftool.found", ver=version))
        else:
            self.banner.setText(
                f"⚠ {self.i18n.t('exiftool.missing.title')}\n"
                f"{self.i18n.t('exiftool.missing.body')}"
            )
            self.banner.show()
            self.btn_preview.setEnabled(False)

    # ---- 診断 ----------------------------------------------------------
    def _diagnose(self) -> None:
        """exiftool が使えるか診断し、OK/NG と対処方法を表示する。"""
        self._check_exiftool()  # バナーと概要表示も最新化する
        version = self.exiftool.version() if self.exiftool.available else None
        if version:
            QMessageBox.information(
                self,
                self.i18n.t("diag.title"),
                self.i18n.t("diag.ok.body", ver=version, path=self.exiftool.exe or ""),
            )
        else:
            QMessageBox.warning(
                self, self.i18n.t("diag.title"), self.i18n.t("diag.ng.body")
            )

    # ---- 操作 ----------------------------------------------------------
    def _add_folder(self) -> None:
        path = QFileDialog.getExistingDirectory(
            self, self.i18n.t("dialog.add_folder"), self.config.get("last_dir", "")
        )
        if path:
            self._add_path(path)
            self._preview()

    def _add_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self, self.i18n.t("dialog.add_files"), self.config.get("last_dir", "")
        )
        if not files:
            return
        for f in files:
            self._add_path(f)
        self._preview()

    def _add_path(self, path: str) -> None:
        if path not in self.paths:
            self.paths.append(path)
            self.config.set("last_dir", str(Path(path).parent))
            self.config.save()

    def _clear_paths(self) -> None:
        self.paths.clear()
        self.model.set_items([])
        self.plan = Plan()
        self.btn_execute.setEnabled(False)
        self.lbl_summary.setText(self.i18n.t("summary.idle"))

    # ---- 設定変更 ------------------------------------------------------
    def _current_date_source(self) -> str:
        return "exif" if self.rb_exif.isChecked() else "file_modify"

    def _current_pattern(self) -> str:
        data = self.cmb_pattern.currentData()
        if data is not None:
            return str(data)
        return self.edit_pattern.text().strip()

    def _current_video_time(self) -> str:
        data = self.cmb_video_time.currentData()
        return str(data) if data else VIDEO_TIME_LOCAL

    def _on_settings_changed(self, *_args) -> None:
        if self._building:
            return
        self.config.set("date_source", self._current_date_source())
        self.config.set("recursive", self.chk_recursive.isChecked())
        self.config.set("video_time_source", self._current_video_time())
        self.config.save()
        self._update_video_note()

    def _on_lang_combo_changed(self, *_args) -> None:
        if self._building:
            return
        code = self.cmb_lang.currentData()
        if code:
            self._change_language(str(code))

    def _on_preset_changed(self, _index: int) -> None:
        if self._building:
            return
        data = self.cmb_pattern.currentData()
        if data is not None:
            self.config.set("naming_pattern", str(data))
            self.config.save()
        self._update_pattern_edit_visibility()
        if data is None:
            self.edit_pattern.setFocus()

    def _on_pattern_edited(self, text: str) -> None:
        self.config.set("naming_pattern", text)
        self.config.save()
        custom_index = self.cmb_pattern.count() - 1
        if self.cmb_pattern.currentIndex() != custom_index:
            self.cmb_pattern.setCurrentIndex(custom_index)

    def _change_language(self, code: str) -> None:
        self.i18n.lang = code
        self.config.set("language", code)
        self.config.save()
        self._populate_lang_combo()
        self._populate_pattern_combo()
        self._populate_video_time_combo()
        self._retranslate()
        self._check_exiftool()

    # ---- プレビュー / 実行 / undo --------------------------------------
    def _preview(self) -> None:
        if not self.paths:
            QMessageBox.information(self, __app_name__, self.i18n.t("msg.no_folder"))
            return
        pattern = self._current_pattern()
        if not pattern:
            QMessageBox.warning(self, __app_name__, self.i18n.t("naming.custom_hint"))
            return
        self.config.set("naming_pattern", pattern)
        self._on_settings_changed()
        self.btn_preview.setEnabled(False)
        self.btn_execute.setEnabled(False)
        self.lbl_summary.setText(self.i18n.t("summary.scanning"))
        self.progress.show()
        self.worker = ScanWorker(
            self.paths,
            self.chk_recursive.isChecked(),
            self.exiftool,
            pattern,
            self._current_date_source(),
            self._current_video_time(),
            self,
        )
        self.worker.done.connect(self._on_scanned)
        self.worker.failed.connect(self._on_scan_failed)
        self.worker.start()

    def _on_scanned(self, items: list[PlanItem]) -> None:
        self.plan = Plan(items)
        self.model.set_items(items)
        self.progress.hide()
        self.btn_preview.setEnabled(True)
        self.btn_execute.setEnabled(any(it.selectable for it in items))
        self.lbl_summary.setText(
            self.i18n.t(
                "summary.scanned",
                total=self.plan.total,
                ok=self.plan.ok_count,
                skip=self.plan.skip_count,
            )
        )

    def _on_scan_failed(self, message: str) -> None:
        self.progress.hide()
        self.btn_preview.setEnabled(True)
        self.lbl_summary.setText(self.i18n.t("msg.scan_failed", err=message))
        QMessageBox.warning(self, __app_name__, self.i18n.t("msg.scan_failed", err=message))

    def _execute(self) -> None:
        count = sum(1 for it in self.plan.items if it.checked and it.selectable)
        if count == 0:
            return
        text = self.i18n.t("msg.exec_confirm", n=count)
        uncertain = self.plan.uncertain_count
        if uncertain:
            text += "\n\n" + self.i18n.t("msg.exec_confirm_uncertain", u=uncertain)
        answer = QMessageBox.question(self, __app_name__, text)
        if answer != QMessageBox.Yes:
            return
        try:
            done, _op = execute(self.plan.items, operations_dir())
        except OSError as exc:
            QMessageBox.critical(self, __app_name__, str(exc))
            return
        QMessageBox.information(
            self, __app_name__, self.i18n.t("msg.done_renamed", n=done)
        )
        self._preview()

    def _undo(self) -> None:
        restored = undo_latest(operations_dir())
        if restored == 0:
            QMessageBox.information(self, __app_name__, self.i18n.t("msg.undo_none"))
            return
        QMessageBox.information(
            self, __app_name__, self.i18n.t("msg.undo_done", n=restored)
        )
        self._preview()

    # ---- 終了 ----------------------------------------------------------
    def closeEvent(self, event) -> None:  # noqa: N802 - Qt シグネチャ
        self.config.set("window_w", self.width())
        self.config.set("window_h", self.height())
        self.config.set("naming_pattern", self._current_pattern())
        self.config.save()
        super().closeEvent(event)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version__)
    window = MainWindow()
    window.show()
    return app.exec()

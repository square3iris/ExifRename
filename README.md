写真・動画を撮影日時（EXIF）またはファイル更新日時でリネームする、Windows・macOS 対応のデスクトップツールです。
「写真 リネーム EXIF」「撮影日時でファイル名を整理」「動画 リネーム ツール」などで探している人向け。

A desktop tool for Windows and macOS that renames photos and videos using the EXIF taken date or the file modified date.

Designed for users searching for:

- Rename photos by EXIF date
- Organize filenames by taken date / file modified date
- Cross-platform media renamer (Windows / macOS)

---

## 日本語

### 概要

* フォルダを指定すると、中の写真・動画を **撮影日時** または **ファイル更新日時** でリネームします。
* 実行前に **プレビュー**（変更前 → 変更後）で必ず確認できます。意図しない名前変更を防ぎます。
* 同名が既にある場合は `-1`, `-2` … を付けて自動回避します。
* 実行後はワンクリックで **元に戻す（undo）** ことができます。
* 命名パターンはプリセット切替＋カスタム入力に対応します。

### 開発を支援

ExifRename は無料で公開しているフリーツールです。気に入っていただけたら、開発の継続のためにご支援いただけると励みになります。

[![Support via PayPal](https://img.shields.io/badge/PayPal-%E6%94%AF%E6%8F%B4%E3%81%99%E3%82%8B-0070ba?logo=paypal&logoColor=white)](https://paypal.me/square3iris)

* PayPal: <https://paypal.me/square3iris>

支援は任意です。支援の有無で機能が制限されることはありません。

### 主な機能

| 機能           | 内容                                                    |
| ------------ | ----------------------------------------------------- |
| 日付ソース 2 モード  | ファイル更新日時 / EXIF 撮影日時 を切替                             |
| 日時なしは対象外     | EXIF 撮影日時モードで日時が無いファイルはリネームしない（スキップ）                 |
| 動画の時刻        | 動画（MOV/MP4）は「撮影時の現地時刻」/「UTC」を選択。静止画の時刻と揃えられる          |
| 命名パターン       | プリセット 4 種＋カスタム（strftime 形式）                            |
| プレビュー        | 変更前 → 変更後を一覧確認してから実行                                  |
| 重複回避         | 同名時は `-1`, `-2` … を付与                                 |
| 再帰処理         | サブフォルダもまとめて処理                                         |
| 取り消し（undo）   | 直近のリネームを元に戻す                                          |
| EXIF 設定診断     | exiftool の利用可否（OK/NG）を判定し、未導入時はインストール方法を表示          |
| 多言語          | 日本語 / English ＋ JSON を 1 つ置くだけで任意の言語を追加              |
| クロスプラットフォーム  | Windows / macOS（Linux はベストエフォート）                        |

### 動作環境

| 項目     | 必要条件                                            | 推奨             |
| ------ | ----------------------------------------------- | -------------- |
| OS     | Windows 10 (22H2 以降) / macOS / Linux            | Windows 11     |
| Python | 3.11 以上                                         | 3.13           |
| 依存     | PySide6                                         | 最新版            |
| 外部ツール  | **exiftool（同梱していません。別途インストールが必要）**             | 最新版            |

### exiftool のインストール（必須）

本ツールは日時の読み取りに **exiftool** を利用します。**同梱していない**ため、別途インストールして `PATH` を通してください。未検出の場合は起動時にインストール方法を画面に表示します。画面右上の **「EXIF設定診断」** ボタンで、いつでも利用可否（OK/NG）を確認できます。

* **Windows**: <https://exiftool.org> から Windows 版を入手し、`exiftool(-k).exe` を **`exiftool.exe` にリネーム**して、`PATH` の通ったフォルダ（例: `C:\Windows` もしくは任意フォルダ＋PATH 追加）へ置く。
* **macOS**: `brew install exiftool`
* **Linux**: `sudo apt install libimage-exiftool-perl`

### インストールと起動

**ソースから実行する場合**

```text
pip install -r requirements.txt
cd source
python entry_gui.py
```

または `source/bin/start_gui.cmd`（Windows）/ `source/bin/start_gui.command`（macOS）をダブルクリックします。

**配布アプリ（Windows）**: [Releases](https://github.com/square3iris/ExifRename/releases) から配布 ZIP を展開し、`ExifRename.exe` をダブルクリックします（Python 不要）。macOS 版は GitHub Actions でビルドします。

### 起動できないとき

**Windows: 「スマート アプリ コントロールが安全でない可能性のあるアプリをブロックしました」と表示される**

配布アプリ（exe）は**コード署名していない**ため、Windows 11 の **スマート アプリ コントロール（Smart App Control）** が有効だとブロックされることがあります。次のいずれかで回避できます。

* **スマート アプリ コントロールをオフにする**: 「設定 → プライバシーとセキュリティ → Windows セキュリティ → アプリとブラウザーのコントロール → スマート アプリ コントロール → オフ」。2026 年 4 月の更新（KB5083769）以降は再びオンに戻せます。
* **ソースから実行する**（Python 3.11 以上が必要）: 上記「ソースから実行する場合」の手順で起動します。

補足:

* プロパティの「ブロックの解除」や `Unblock-File` では解決しません（SAC は署名の有無で判定するため）。
* 本アプリは onedir 形式のため、`ExifRename.exe` 単体を別の場所へ移動しても動作しません。展開したフォルダごと（同じフォルダにある `_internal` を含めて）使用してください。

### 命名パターン

| # | パターン（strftime）        | 例                      |
| - | --------------------- | ---------------------- |
| 1 | `%Y-%m%d_%H%M%S`（既定） | `2023-1231_235959.jpg` |
| 2 | `%Y%m%d_%H%M%S`       | `20231231_235959.jpg`  |
| 3 | `%Y-%m-%d_%H%M%S`     | `2023-12-31_235959.jpg` |
| 4 | `%Y-%m-%d %H.%M.%S`   | `2023-12-31 23.59.59.jpg` |
| 5 | カスタム                  | 例: `%Y%m%d-%H%M%S`      |

* 拡張子は元のまま維持します。
* 日時は **exiftool が返した値そのまま**を使い、タイムゾーン変換は行いません。

### ディレクトリ構成

```text
ExifRename/
├ README.md
├ LICENSE
├ .gitattributes
├ requirements.txt
├ docs/        ja / en のドキュメント
├ archive/     配布 ZIP の出力先（ビルド時に生成。Git 管理外）
├ packaging/   配布アプリの PyInstaller spec (ExifRename.spec)
└ source/      実行エントリ・本体パッケージ・実行時データ
    ├ entry_gui.py   起動エントリ
    ├ exifrename/    本体パッケージ（exiftool 連携・命名・undo・i18n・GUI）
    ├ scripts/       ビルドスクリプト (build_app.py)
    ├ bin/           起動用 .cmd / .sh / .command
    ├ config/        設定 + config/lang/ 外部言語 JSON（個人環境。Git 管理外）
    ├ logs/          実行ログ（Git 管理外）
    └ operations/    リネーム履歴＝undo 用（Git 管理外）
```

### 配布アプリのビルド（開発者向け）

```text
pip install -r requirements.txt      # pyinstaller を含む
python source/scripts/build_app.py   # -> archive/<os>/ExifRename_v<version>_<os>.zip
```

macOS 版は PyInstaller がクロスコンパイル非対応のため Windows からは生成できません。`.github/workflows/build-macos.yml` が GitHub Actions の macOS ランナー上で `archive/mac/` に arm64 の ZIP を作成します。

### 注意事項（必ずお読みください）

Caution

**リネームはファイル名を変更する操作です。** 重要なデータは事前にバックアップしてください。ご利用は**自己責任**でお願いします。

* 初回はテスト用のフォルダで動作を確認してから本番運用してください。
* プレビューで内容を確認してから実行してください。実行後は「元に戻す」で直近の操作を取り消せます。
* 本ソフトは現状のまま提供されます。重要なデータのバックアップは別途取得してください。

### 既知の制限・サポートについて

* 作者のスキル上の制約により、**サポートはベストエフォート（可能な範囲）** となります。
* macOS / Linux 対応はベストエフォートです。実機の macOS では未検証です。
* 動画（MOV/MP4）は既定で「撮影時の現地時刻」（ファイルに記録された `Keys:CreationDate`）を使用します。この記録が無い動画は UTC 値を使うため、撮影地の現地時刻とズレる場合があります（一覧では「時刻要確認」と表示）。
* 既知の不具合は `docs/ja/CHANGELOG.md` および `docs/ja/ROADMAP_AND_TODO.md` に随時記載します。

### ライセンス

MIT License（`LICENSE` を参照）。

---

## English

### Overview

* Point it at a folder and it renames the photos and videos inside using the **taken date** or the **file modified date**.
* You can always **preview** (before → after) before applying, so nothing is renamed by accident.
* If a name already exists, `-1`, `-2`, … are appended automatically.
* After applying, you can **undo** the most recent run with one click.
* Naming patterns can be chosen from presets or entered as a custom pattern.

### Support development

ExifRename is free software. If you find it useful, your support helps cover continued development.

[![Support via PayPal](https://img.shields.io/badge/PayPal-Support-0070ba?logo=paypal&logoColor=white)](https://paypal.me/square3iris)

* PayPal: <https://paypal.me/square3iris>

Donations are optional and never limit any features.

### Main features

| Feature            | Description                                                        |
| ------------------ | ------------------------------------------------------------------ |
| Two date sources   | Toggle between file modified date and EXIF taken date               |
| Skip when no date  | In EXIF mode, files without a date are not renamed                  |
| Video time         | Choose "local time of shooting" or "UTC" for videos (MOV/MP4) to match still images |
| Naming patterns    | Four presets plus a custom (strftime) pattern                      |
| Preview            | Review before → after in a list before applying                    |
| Collision handling | Appends `-1`, `-2`, … when a name already exists                    |
| Recursive          | Process subfolders as well                                         |
| Undo               | Restore the most recent rename run                                 |
| EXIF setup check   | One-click OK/NG check for exiftool, with install guidance when missing |
| Languages          | Japanese / English, plus any language you add with a single JSON   |
| Cross-platform     | Windows / macOS (Linux best-effort)                                |

### Requirements

| Item       | Required                                              | Recommended  |
| ---------- | ----------------------------------------------------- | ------------ |
| OS         | Windows 10 (22H2+) / macOS / Linux                    | Windows 11   |
| Python     | 3.11+                                                 | 3.13         |
| Dependency | PySide6                                               | Latest       |
| External   | **exiftool (not bundled; must be installed separately)** | Latest    |

### Install exiftool (required)

This tool uses **exiftool** to read dates. It is **not bundled**, so install it and put it on your `PATH`. If it is missing, install guidance is shown on startup. The **"Check EXIF setup"** button at the top right lets you verify availability (OK/NG) at any time.

* **Windows**: get the Windows build from <https://exiftool.org>, rename `exiftool(-k).exe` to **`exiftool.exe`**, and place it in a folder on your `PATH`.
* **macOS**: `brew install exiftool`
* **Linux**: `sudo apt install libimage-exiftool-perl`

### Install and run

**Running from source**

```text
pip install -r requirements.txt
cd source
python entry_gui.py
```

Or double-click `source/bin/start_gui.cmd` (Windows) / `source/bin/start_gui.command` (macOS).

**Packaged app (Windows)**: download the ZIP from [Releases](https://github.com/square3iris/ExifRename/releases), extract it and double-click `ExifRename.exe` (no Python required). The macOS build is produced by GitHub Actions.

### If the app will not start

**Windows: "Smart App Control blocked an app that might be unsafe"**

The packaged app (exe) is **not code-signed**, so Windows 11 **Smart App Control** may block it. You can work around this in either way:

* **Turn Smart App Control off**: "Settings → Privacy & security → Windows Security → App & browser control → Smart App Control → Off". Since the April 2026 update (KB5083769) it can be turned back on.
* **Run from source** (requires Python 3.11+): follow the "Running from source" steps above.

Notes:

* Right-click → "Unblock" or `Unblock-File` does **not** help (SAC decides based on the signature).
* This app uses the onedir format, so moving `ExifRename.exe` by itself will not work. Keep the whole extracted folder together (including the `_internal` folder next to it).

### Naming patterns

| # | Pattern (strftime)      | Example                    |
| - | ----------------------- | -------------------------- |
| 1 | `%Y-%m%d_%H%M%S` (default) | `2023-1231_235959.jpg`  |
| 2 | `%Y%m%d_%H%M%S`         | `20231231_235959.jpg`      |
| 3 | `%Y-%m-%d_%H%M%S`       | `2023-12-31_235959.jpg`    |
| 4 | `%Y-%m-%d %H.%M.%S`     | `2023-12-31 23.59.59.jpg`  |
| 5 | Custom                  | e.g. `%Y%m%d-%H%M%S`       |

* The extension is kept as-is.
* The date is used **exactly as exiftool returns it**; no timezone conversion is performed.

### Layout

```text
ExifRename/
├ README.md
├ LICENSE
├ .gitattributes
├ requirements.txt
├ docs/        ja / en documentation
├ archive/     output for the distribution ZIPs (generated at build time; not committed)
├ packaging/   PyInstaller spec for the distribution app (ExifRename.spec)
└ source/      entry point, main package and runtime data
    ├ entry_gui.py   launch entry
    ├ exifrename/    main package (exiftool, naming, undo, i18n, GUI)
    ├ scripts/       build scripts (build_app.py)
    ├ bin/           launcher .cmd / .sh / .command files
    ├ config/        settings + config/lang/ external language JSON (per-environment; not committed)
    ├ logs/          runtime logs (not committed)
    └ operations/    rename history for undo (not committed)
```

### Building the distribution app (for developers)

```text
pip install -r requirements.txt      # includes pyinstaller
python source/scripts/build_app.py   # -> archive/<os>/ExifRename_v<version>_<os>.zip
```

The macOS build cannot be produced on Windows because PyInstaller does not cross-compile. `.github/workflows/build-macos.yml` builds the arm64 ZIP under `archive/mac/` on GitHub-hosted macOS runners.

### Notes (please read first)

Caution

**Renaming changes file names.** Back up important data beforehand. Use at your own risk.

* Test on a sample folder first.
* Check the preview before applying. After applying, "Undo" restores the most recent run.
* The software is provided as is. Please keep separate backups of important data.

### Known limitations and support

* Due to the author's skill limitations, **support is best-effort** only.
* macOS / Linux support is best-effort and has not been verified on real macOS hardware.
* Videos (MOV/MP4) use the local time of shooting recorded in the file (`Keys:CreationDate`) by default. When that record is missing, the UTC value is used, which may differ from the local recording time (shown as "check time" in the list).
* Known issues are recorded in `docs/en/CHANGELOG.md` and `docs/en/ROADMAP_AND_TODO.md`.

### License

MIT License (see `LICENSE`).

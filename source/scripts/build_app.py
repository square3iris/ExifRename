"""配布アプリをビルドして ZIP にまとめる（開発者向け）。

    python source/scripts/build_app.py
    -> archive/<os>/ExifRename_v<version>_<os>.zip

PyInstaller はクロスコンパイル非対応。macOS 版は GitHub Actions で作成する。
"""

from __future__ import annotations

import platform
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "packaging" / "ExifRename.spec"
DIST = ROOT / "dist"
ARCHIVE = ROOT / "archive"
APP_NAME = "ExifRename"


def read_version() -> str:
    text = (ROOT / "source" / "exifrename" / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    return match.group(1) if match else "0.0.0"


def os_tag() -> str:
    system = platform.system()
    return {"Windows": "win64", "Darwin": "mac"}.get(system, "linux")


def build() -> None:
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", str(SPEC)],
        cwd=ROOT,
        check=True,
    )


def make_zip() -> Path:
    version = read_version()
    tag = os_tag()
    out_dir = ARCHIVE / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{APP_NAME}_v{version}_{tag}.zip"

    app_dir = DIST / APP_NAME
    if not app_dir.is_dir():
        raise FileNotFoundError(f"build output not found: {app_dir}")

    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(app_dir.rglob("*")):
            zf.write(path, path.relative_to(DIST))
    return out


def main() -> int:
    build()
    out = make_zip()
    print(f"built: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

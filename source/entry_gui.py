"""ExifRename - GUI 起動エントリ。

使い方:
    cd source
    python entry_gui.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# パッケージ（exifrename/）を import できるようにする
sys.path.insert(0, str(Path(__file__).resolve().parent))

from exifrename.gui.main_window import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())

"""Make the package importable when Streamlit runs a page directly."""

from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent
for path in (ROOT / "src", APP_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

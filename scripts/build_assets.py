#!/usr/bin/env python
"""Regenerate every table and figure in the analysis from the logged CSV."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "src"))

from orth_edit.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(["all"]))

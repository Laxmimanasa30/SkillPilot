"""Shared pytest fixtures."""
from __future__ import annotations

import sys
from pathlib import Path

# Make ``app`` importable when tests are run from any directory.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

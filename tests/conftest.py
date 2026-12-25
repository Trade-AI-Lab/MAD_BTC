"""Tests of the active breakout pipeline. Run from the repo root: .venv/bin/python -m pytest -q tests"""
import os, sys
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ML = os.path.join(ROOT, "src", "meta_labeling")
sys.path.insert(0, ML)
HAS_PIT = os.path.exists(os.path.join(ROOT, "data", "perp_pit", "exchange_info.csv"))
needs_pit = pytest.mark.skipif(not HAS_PIT, reason="data/perp_pit not present (git-ignored)")

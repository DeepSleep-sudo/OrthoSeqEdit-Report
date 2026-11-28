"""Smoke tests for the analysis package.

Run with ``pytest -q`` from the repository root.
"""
from __future__ import annotations

from pathlib import Path

from orth_edit.curves import read_curves
from orth_edit.metrics import BASELINE_RETENTION, nstar
from orth_edit.tables import batch_table, component_table, read_wall_times

ROOT = Path(__file__).resolve().parents[1]


def test_nstar_crosses_threshold() -> None:
    points = read_curves(ROOT / "data" / "comp_curves.csv")
    memit = [p for p in points if p.method == "MEMIT" and p.batch == 1]
    assert nstar(memit) == 300
    assert nstar(memit, baseline=BASELINE_RETENTION) == 300


def test_all_runs_present() -> None:
    points = read_curves(ROOT / "data" / "comp_curves.csv")
    runs = {p.run for p in points}
    assert len(runs) == 9
    assert len(points) == 72


def test_tables_have_expected_shape() -> None:
    points = read_curves(ROOT / "data" / "comp_curves.csv")
    wall = read_wall_times(ROOT / "data" / "runs.csv")
    component = component_table(points)
    batch = batch_table(points, wall)
    # Header plus nine data rows; booktabs rules are not counted.
    assert component.count("\\\\") == 10
    assert batch.count("\\\\") == 10

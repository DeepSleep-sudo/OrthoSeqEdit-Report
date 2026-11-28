"""Load the logged E/G/S curves that back the analysis.

The CSV is the single source of truth for the analysis.  Each row is one
checkpoint of one run:

    method, orth, history, bs, n, E, G, S, S_ret, run

`orth` and `history` are the two binary components of the study:
MEMIT (no, no), AlphaEdit (yes, no), BetaEdit (yes, yes).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

METHOD_ORDER = ("MEMIT", "AlphaEdit", "BetaEdit")
PROPERTY = {
    "MEMIT": (False, False),
    "AlphaEdit": (True, False),
    "BetaEdit": (True, True),
}
METRICS = ("E", "G", "S", "S_ret")


@dataclass(frozen=True)
class CurvePoint:
    method: str
    orth: bool
    history: bool
    batch: int
    n: int
    efficacy: float
    generalization: float
    specificity: float
    retention: float
    run: str

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "CurvePoint":
        return cls(
            method=row["method"].strip(),
            orth=row["orth"].strip().lower() == "yes",
            history=row["history"].strip().lower() == "yes",
            batch=int(row["bs"]),
            n=int(row["n"]),
            efficacy=float(row["E"]),
            generalization=float(row["G"]),
            specificity=float(row["S"]),
            retention=float(row["S_ret"]),
            run=row["run"].strip(),
        )

    def metric(self, name: str) -> float:
        return {
            "E": self.efficacy,
            "G": self.generalization,
            "S": self.specificity,
            "S_ret": self.retention,
        }[name]


def read_curves(path: str | Path) -> list[CurvePoint]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return [CurvePoint.from_row(row) for row in csv.DictReader(handle)]


def split_by_run(points: list[CurvePoint]) -> dict[str, list[CurvePoint]]:
    runs: dict[str, list[CurvePoint]] = {}
    for point in points:
        runs.setdefault(point.run, []).append(point)
    for run in runs.values():
        run.sort(key=lambda point: point.n)
    return runs


def series(
    points: list[CurvePoint], method: str, batch: int, metric: str
) -> tuple[list[int], list[float]]:
    selected = [p for p in points if p.method == method and p.batch == batch]
    selected.sort(key=lambda point: point.n)
    return [p.n for p in selected], [p.metric(metric) for p in selected]

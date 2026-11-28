"""Capacity and checkpoint metrics used in the analysis.

`N*` is the first checkpoint at which held-out retention falls by at least
`DELTA` relative to the pre-edit baseline.  A run that never crosses the
threshold is reported as ``None`` and rendered as ``>500``.
"""
from __future__ import annotations

from dataclasses import dataclass

from .curves import CurvePoint, split_by_run

BASELINE_RETENTION = 0.8667
DELTA = 0.05
TABLE_CHECKPOINTS = (100, 200, 500)


def point_at(points: list[CurvePoint], n: int) -> CurvePoint | None:
    for point in points:
        if point.n == n:
            return point
    return None


def nstar(points: list[CurvePoint], baseline: float = BASELINE_RETENTION) -> int | None:
    threshold = baseline - DELTA
    for point in sorted(points, key=lambda item: item.n):
        if point.retention <= threshold:
            return point.n
    return None


@dataclass(frozen=True)
class RunSummary:
    run: str
    method: str
    batch: int
    nstar: int | None
    final: CurvePoint


def summarize(points: list[CurvePoint]) -> list[RunSummary]:
    """One summary per run, using the last logged checkpoint as the final panel."""
    summaries = []
    for run, run_points in split_by_run(points).items():
        final = run_points[-1]
        summaries.append(
            RunSummary(
                run=run,
                method=final.method,
                batch=final.batch,
                nstar=nstar(run_points),
                final=final,
            )
        )
    summaries.sort(key=lambda item: (item.method, item.batch))
    return summaries


def fmt(value: float | None, digits: int = 3) -> str:
    if value is None:
        return "--"
    return f"{value:.{digits}f}"


def fmt_nstar(value: int | None) -> str:
    return ">500" if value is None else str(value)


def fmt_wall(seconds: float | int | None) -> str:
    return "--" if seconds is None else f"{int(seconds)}"

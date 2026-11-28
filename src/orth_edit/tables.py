"""Render the analysis tables as LaTeX and Markdown.

Tables are intentionally small and data-driven: every number comes from
`data/comp_curves.csv`, and wall-clock times come from `data/runs.csv`.
"""
from __future__ import annotations

import csv
from pathlib import Path

from .curves import CurvePoint, METHOD_ORDER
from .metrics import (
    TABLE_CHECKPOINTS,
    RunSummary,
    fmt,
    fmt_nstar,
    fmt_wall,
    nstar,
    point_at,
    summarize,
)


def read_wall_times(path: str | Path) -> dict[str, int]:
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return {row["run"]: int(row["wall_seconds"]) for row in csv.DictReader(handle)}


def _summary_by_run(points: list[CurvePoint]) -> dict[str, RunSummary]:
    return {item.run: item for item in summarize(points)}


def component_table(points: list[CurvePoint]) -> str:
    """Nine rows: three methods at N = 100, 200 and 500, batch size 1."""
    lines = [
        r"\begin{tabular}{@{}llrrrrr@{}}",
        r"\toprule",
        r"Method & N & Eff. & Gen. & Spe. & $S_{\mathrm{ret}}$ & $N^*$ \\",
        r"\midrule",
    ]
    for method in METHOD_ORDER:
        method_points = [p for p in points if p.method == method and p.batch == 1]
        threshold = nstar(method_points)
        for n in TABLE_CHECKPOINTS:
            point = point_at(method_points, n)
            if point is None:
                continue
            nstar_cell = fmt_nstar(threshold) if n == TABLE_CHECKPOINTS[-1] else ""
            lines.append(
                f"{method} & {n} & {fmt(point.efficacy)} & {fmt(point.generalization)} & "
                f"{fmt(point.specificity)} & {fmt(point.retention)} & {nstar_cell} \\\\"
            )
        lines.append(r"\midrule" if method != METHOD_ORDER[-1] else r"\bottomrule")
    lines.append(r"\end{tabular}")
    return "\n".join(lines)


def batch_table(points: list[CurvePoint], wall: dict[str, int]) -> str:
    """Nine rows: three methods at batch size 1, 10 and 100, final panel."""
    lines = [
        r"\begin{tabular}{@{}lrrrrr@{}}",
        r"\toprule",
        r"Method & bs & Eff. & Gen. & Spe. & wall (s) \\",
        r"\midrule",
    ]
    for method in METHOD_ORDER:
        method_points = [p for p in points if p.method == method]
        for batch in (1, 10, 100):
            run_points = [p for p in method_points if p.batch == batch]
            if not run_points:
                continue
            final = run_points[-1]
            lines.append(
                f"{method} & {batch} & {fmt(final.efficacy)} & "
                f"{fmt(final.generalization)} & {fmt(final.specificity)} & "
                f"{fmt_wall(wall.get(final.run))} \\\\"
            )
        if method != METHOD_ORDER[-1]:
            lines.append(r"\midrule")
    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    return "\n".join(lines)


def markdown_table(points: list[CurvePoint], wall: dict[str, int]) -> str:
    lines = [
        "# Orthogonal component study",
        "",
        "LLaMA-3-8B-Instruct, CounterFact, 500 sequential edits, batch size 1 unless noted.",
        f"Retention baseline = 0.8667; $N^*$ threshold = baseline - 0.05.",
        "",
        "## Component panel (batch size 1)",
        "",
        "| Method | N | Eff. | Gen. | Spe. | S_ret | N* |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for method in METHOD_ORDER:
        method_points = [p for p in points if p.method == method and p.batch == 1]
        threshold = nstar(method_points)
        for n in TABLE_CHECKPOINTS:
            point = point_at(method_points, n)
            if point is None:
                continue
            nstar_cell = fmt_nstar(threshold) if n == TABLE_CHECKPOINTS[-1] else ""
            lines.append(
                f"| {method} | {n} | {fmt(point.efficacy)} | {fmt(point.generalization)} | "
                f"{fmt(point.specificity)} | {fmt(point.retention)} | {nstar_cell} |"
            )
    lines += [
        "",
        "## Batch-size panel (final checkpoint, N = 500)",
        "",
        "| Method | bs | Eff. | Gen. | Spe. | wall (s) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for method in METHOD_ORDER:
        for batch in (1, 10, 100):
            run_points = [p for p in points if p.method == method and p.batch == batch]
            if not run_points:
                continue
            final = run_points[-1]
            lines.append(
                f"| {method} | {batch} | {fmt(final.efficacy)} | "
                f"{fmt(final.generalization)} | {fmt(final.specificity)} | "
                f"{fmt_wall(wall.get(final.run))} |"
            )
    return "\n".join(lines) + "\n"


def write_tables(
    points: list[CurvePoint], wall: dict[str, int], outdir: str | Path
) -> None:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "component.tex").write_text(component_table(points) + "\n", encoding="utf-8")
    (out / "batch.tex").write_text(batch_table(points, wall) + "\n", encoding="utf-8")
    (out / "tables.md").write_text(markdown_table(points, wall), encoding="utf-8")

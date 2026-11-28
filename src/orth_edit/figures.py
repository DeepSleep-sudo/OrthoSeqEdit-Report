"""Publication-style figures for the analysis.

Two figures are produced:

* ``egs_row.pdf``   -- E/G/S at batch size 1, one panel per metric.
* ``batch_grid.pdf`` -- E/G/S across batch sizes 1/10/100, one panel per
  (metric, method) pair.

Colors and markers match the published figures so generated figures can be dropped
into ``figures`` without further edits.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .curves import METHOD_ORDER, CurvePoint, series  # noqa: E402

COLORS = {"MEMIT": "#b2182b", "AlphaEdit": "#2166ac", "BetaEdit": "#1b7837"}
LABELS = {"E": "Efficacy", "G": "Generalization", "S": "Specificity"}
BATCHES = (1, 10, 100)
BATCH_COLORS = {1: "#1f77b4", 10: "#ff7f0e", 100: "#2ca02c"}


def _style() -> None:
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "legend.fontsize": 9,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "axes.grid": True,
            "grid.alpha": 0.3,
            "figure.dpi": 200,
        }
    )


def plot_egs_row(points: list[CurvePoint], out: str | Path) -> None:
    _style()
    fig, axes = plt.subplots(1, 3, figsize=(14, 5), sharey=True)
    for ax, metric in zip(axes, ("E", "G", "S")):
        for method in METHOD_ORDER:
            xs, ys = series(points, method, 1, metric)
            ax.plot(xs, ys, marker="o", ms=3, lw=1.4, color=COLORS[method], label=method)
        ax.set_title(LABELS[metric])
        ax.set_xlabel("edits N")
        ax.set_ylim(0, 1.02)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("score")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def plot_batch_grid(points: list[CurvePoint], out: str | Path) -> None:
    _style()
    fig, axes = plt.subplots(3, 3, figsize=(14, 8.5), sharex=True, sharey=True)
    for row, metric in enumerate(("E", "G", "S")):
        for col, method in enumerate(METHOD_ORDER):
            ax = axes[row, col]
            for batch in BATCHES:
                xs, ys = series(points, method, batch, metric)
                if xs:
                    ax.plot(
                        xs,
                        ys,
                        marker="o",
                        ms=3,
                        lw=1.4,
                        color=BATCH_COLORS[batch],
                        label=f"bs={batch}",
                    )
            ax.set_ylim(0, 1.02)
            ax.grid(alpha=0.3)
            if row == 0:
                ax.set_title(method)
            if col == 0:
                ax.set_ylabel(f"{LABELS[metric]}\nscore")
            if row == 2:
                ax.set_xlabel("edits N")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.01))
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)


def write_figures(points: list[CurvePoint], outdir: str | Path) -> None:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    plot_egs_row(points, out / "egs_row.pdf")
    plot_batch_grid(points, out / "batch_grid.pdf")

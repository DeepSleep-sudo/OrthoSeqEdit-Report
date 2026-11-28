"""Command-line entry point: ``orth-edit {tables,figures,all}``."""
from __future__ import annotations

import argparse
from pathlib import Path

from .curves import read_curves
from .figures import write_figures
from .tables import read_wall_times, write_tables


def _paths(args: argparse.Namespace) -> tuple[Path, Path]:
    return Path(args.data), Path(args.runs)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="orth-edit", description=__doc__)
    parser.add_argument("--data", default="data/comp_curves.csv", help="checkpoint CSV")
    parser.add_argument("--runs", default="data/runs.csv", help="run metadata CSV")
    parser.add_argument("--out", default="results/tables", help="table output directory")
    parser.add_argument("--figdir", default="figures", help="figure output directory")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("tables", help="write LaTeX and Markdown tables")
    sub.add_parser("figures", help="write the two analysis figures")
    sub.add_parser("all", help="write tables and figures")

    args = parser.parse_args(argv)
    data_path, runs_path = _paths(args)
    points = read_curves(data_path)
    wall = read_wall_times(runs_path)

    if args.command in {"tables", "all"}:
        write_tables(points, wall, args.out)
        print(f"tables  -> {Path(args.out).resolve()}")
    if args.command in {"figures", "all"}:
        write_figures(points, args.figdir)
        print(f"figures -> {Path(args.figdir).resolve()}")
    print(f"loaded {len(points)} checkpoints from {data_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

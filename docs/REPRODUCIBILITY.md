# Reproducibility Notes

## Environment

Tested with Python 3.11 and the dependencies in `requirements.txt`
(`matplotlib`, `numpy`). The analysis also emits LaTeX table fragments; compiling those
fragments requires a TeX installation.

## Regenerate everything

From the repository root:

```bash
pip install -e ".[dev]"
python scripts/build_assets.py
```

Expected output:

```text
tables  -> .../results/tables
figures -> .../figures
loaded 72 checkpoints from data/comp_curves.csv
```

The build is deterministic apart from Matplotlib font rasterization in the PDF metadata.
The generated tables are:

- `results/tables/component.tex` — 10 LaTeX rows including the header;
- `results/tables/batch.tex` — 10 rows including the header;
- `results/tables/tables.md`.

## Checks

```bash
pytest -q
```

The three tests assert:

1. `N*(MEMIT, bs=1) == 300`;
2. nine runs and 72 checkpoints are present;
3. both generated tables have one header plus nine data rows.

Expected `N*` values from the CSV:

| method | bs=1 | bs=10 | bs=100 |
|---|---:|---:|---:|
| MEMIT | 300 | 400 | >500 |
| AlphaEdit | 400 | >500 | >500 |
| BetaEdit | >500 | >500 | >500 |

## Code map

| module | responsibility |
|---|---|
| `curves.py` | typed CSV row, run grouping, series extraction |
| `metrics.py` | baseline, `N*`, checkpoint lookup, formatting |
| `tables.py` | LaTeX and Markdown tables, data-driven wall times |
| `figures.py` | two analysis figures with the published colors and layout |
| `cli.py` | `orth-edit tables`, `orth-edit figures`, `orth-edit all` |

The generated tables use the same CSV values as the reported results. If you change the CSV,
run `scripts/build_assets.py` and compare `results/tables/*.tex` with the expected values in
`results/tables/tables.md`.

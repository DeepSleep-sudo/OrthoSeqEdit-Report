# Orthogonal Knowledge Editing: Component Ablation

This repository contains the analysis code, configurations, and logged curves for a
controlled ablation of two ingredients that are often bundled under *orthogonal knowledge
editing*: the null-space projection of the update, and the maintenance of edit history.

The experiments edit **LLaMA-3-8B-Instruct** on the first 500 **CounterFact** facts, in a
fixed order, and report Efficacy (Eff.), Generalization (Gen.), and Specificity (Spe.) at
edit budgets of 100, 200, and 500. Retention on a frozen 300-case probe defines the capacity
metric `N*`: the first checkpoint whose retention falls by at least 0.05 from the pre-edit
baseline.

## Results at a glance

At batch size 1 and 500 edits:

| Method | Projection | History | Eff. | Gen. | Spe. | `N*` |
|---|---|:---:|---:|---:|---:|---:|
| MEMIT | no | no | .520 | .520 | .480 | 300 |
| AlphaEdit | yes | no | .840 | .910 | .730 | 400 |
| BetaEdit | yes | yes | .790 | .880 | .740 | >500 |

<p align="center">
  <img src="figures/egs_row.png" width="760" alt="Efficacy, generalization, and specificity for MEMIT, AlphaEdit, and BetaEdit at batch size 1">
</p>

Three findings organize the analysis:

1. **Projection delays collapse.** MEMIT loses Eff. and Gen. after 300 edits; AlphaEdit holds
   both through 500, at the cost of a lower Spe. in the first 100–200 edits.
2. **History trades edit success for retention.** BetaEdit pushes `N*` past 500 and keeps
   Spe. between .710 and .810, while its Eff. is .05–.13 below AlphaEdit in the early stream.
3. **Batch size interacts with both components.** MEMIT's `N*` moves 300 → 400 → >500 as
   batch grows 1 → 10 → 100. AlphaEdit moves 400 → >500 → >500 but loses Eff. at batch 100.
   BetaEdit is flat across batch sizes because its reference implementation updates one
   request at a time internally.

The full tables and the threats to validity are in
[`results/tables/tables.md`](results/tables/tables.md).

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Regenerate the tables and both figures from the logged CSV.
python scripts/build_assets.py

# Optional: run the small analysis test suite.
pytest -q
```

`scripts/build_assets.py` writes:

- `results/tables/component.tex` — nine-row component table at batch size 1;
- `results/tables/batch.tex` — nine-row batch-size table;
- `results/tables/tables.md` — readable Markdown summary;
- `figures/egs_row.pdf` — E/G/S at batch size 1;
- `figures/batch_grid.pdf` — E/G/S across batch sizes 1/10/100.

## Repository layout

```text
.
├── configs/comp/            # nine run configurations (three methods x three batch sizes)
├── data/
│   ├── comp_curves.csv      # 72 logged checkpoints; single source of truth for the analysis
│   ├── runs.csv             # run -> wall-clock time and config
│   └── retention_cf_2000.json
├── docs/
│   ├── EXPERIMENTS.md       # protocol, runner contract, external dependencies
│   └── REPRODUCIBILITY.md   # exact regeneration checks
├── figures/                 # generated vector figures and PNG previews
├── results/tables/          # generated LaTeX/Markdown tables
├── scripts/
│   └── build_assets.py
├── src/orth_edit/
│   ├── curves.py            # typed CSV loader
│   ├── metrics.py           # N*, checkpoint lookup, formatting
│   ├── tables.py            # LaTeX / Markdown tables
│   ├── figures.py           # analysis figures
│   └── cli.py               # `orth-edit tables|figures|all`
└── tests/
```

## Data

`data/comp_curves.csv` has one row per checkpoint:

| column | meaning |
|---|---|
| `method` | MEMIT, AlphaEdit, or BetaEdit |
| `orth` | whether the update is constrained to the preserved-key null space |
| `history` | whether the editor maintains cross-edit key statistics |
| `bs` | batch size (1, 10, 100) |
| `n` | number of edits applied at this checkpoint |
| `E`, `G`, `S` | efficacy, generalization, specificity |
| `S_ret` | specificity on the frozen 300-case retention probe |
| `run` | run identifier, matching `data/runs.csv` |

The baseline retention is 0.8667. `N*` is computed in `orth_edit.metrics.nstar` and is not
hard-coded into the tables.

## Reproducing the editing runs

The analysis above is fully reproducible from the CSV. Re-running the edits requires the
external editing harness and the reference implementations listed in
[`docs/EXPERIMENTS.md`](docs/EXPERIMENTS.md). The nine configurations are included and use
`${ORTH_MODEL}` for the model path; replace it with a local path before launching.

## Scope and limitations

- One model, one dataset, one seed. Absolute numbers are protocol-specific.
- The edit budget stops at 500; `>500` means “not crossed within the stream”, not a capacity
  ceiling.
- BetaEdit’s batch rows are an implementation check: its reference `edit(batch)` path calls
  `batch_edit` once per request, so batch size changes runner grouping and checkpoint
  granularity, not the write rule.
- Only Eff./Gen./Spe. and retention are reported. General ability, throughput, and memory
  are outside this analysis’s scope.

## License

Code and data sources are released under the MIT License; see [`LICENSE`](LICENSE).

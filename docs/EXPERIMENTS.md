# Experiment Protocol

This document records how the nine runs in `data/comp_curves.csv` were produced. The
analysis package is self-contained; the editing harness is an external dependency.

## Design

| arm | projection | history | role |
|---|---|---|---|
| MEMIT | no | no | non-orthogonal, stateless baseline |
| AlphaEdit | yes | no | isolates the null-space projection |
| BetaEdit | yes | yes | adds history-aware key maintenance |

The three arms share the layer set, the closed-form multi-layer objective, the data stream,
and the probe. MEMIT is the non-orthogonal baseline because it differs from AlphaEdit only in
the projection step; ROME would change layer count and update rank at the same time.

## Data and protocol

- Model: `Meta-Llama-3-8B-Instruct`, bf16 weights and inference.
- Dataset: CounterFact, `shuffle=false`, first 500 facts in file order.
- Edits: one request per step at batch size 1; batch sizes 10 and 100 group requests for the
  closed-form solve.
- Checkpoints: `{1, 10, 20, 50, 100, 150, 200, 300, 400, 500}`.
- Panel: the first 100 edited facts, evaluated at every checkpoint.
- Retention: `data/retention_cf_2000.json`, 300 cases from `case_id >= 2000`, 34 relations.
- `N*`: first checkpoint with `S_ret <= 0.8667 - 0.05 = 0.8167`; `>500` means not crossed.
- Hardware: one A100-40GB per run. Total measured wall time is about 7.9 GPU-hours.

## Runs

| run | method | bs | wall (s) | config |
|---|---|---:|---:|---|
| `t2_memit_bs1_n500` | MEMIT | 1 | 3975 | `configs/comp/t2_memit_bs1_n500.yaml` |
| `t2_memit_bs10_n500` | MEMIT | 10 | 1899 | `configs/comp/t2_memit_bs10_n500.yaml` |
| `t2_memit_bs100_n500` | MEMIT | 100 | 1715 | `configs/comp/t2_memit_bs100_n500.yaml` |
| `t2_alpha_bs1_n500` | AlphaEdit | 1 | 4889 | `configs/comp/t2_alpha_bs1_n500.yaml` |
| `t2_alpha_bs10_n500` | AlphaEdit | 10 | 2243 | `configs/comp/t2_alpha_bs10_n500.yaml` |
| `t2_alpha_bs100_n500` | AlphaEdit | 100 | 1748 | `configs/comp/t2_alpha_bs100_n500.yaml` |
| `comp_beta_bs1_n500` | BetaEdit | 1 | 4077 | `configs/comp/comp_beta_bs1_n500.yaml` |
| `comp_beta_bs10_n500` | BetaEdit | 10 | 4078 | `configs/comp/comp_beta_bs10_n500.yaml` |
| `comp_beta_bs100_n500` | BetaEdit | 100 | 3829 | `configs/comp/comp_beta_bs100_n500.yaml` |

## Harness contract

The runs used a small `editbench` harness with three adapters:

- `easy_memit` — multi-layer closed-form MEMIT;
- `easy_alphaedit` — AlphaEdit with a float32 key-stat bridge for bf16 models;
- `easy_betaedit` — BetaEdit with the reference `ProjectionUpdater` and `cache_c` state
  persisted across edits.

The harness expects a YAML config, builds the editor, iterates the edit stream, and writes
one `summary.json` and one `metrics.jsonl` per run. The exact external reference trees are
not vendored here. The environment variables used by the adapters are:

```bash
export EDITBENCH_REF=/path/to/editing_null_space
export EDITBENCH_DATA=/path/to/data
export EDITBENCH_RESULTS=/path/to/results
export EDITBENCH_BETA_ROOT=/path/to/betaedit
export EDITBENCH_BETA_CACHE=/path/to/cache_beta
export ORTH_MODEL=/path/to/Meta-Llama-3-8B-Instruct
```

Render the placeholder in a config, then launch from the harness root:

```bash
python -u core/runner.py /abs/path/to/config.yaml --gpu 0 --hf-home /path/to/hf-cache
```

## From summaries to `comp_curves.csv`

For each run, read the checkpoints that contain both `near` and `heldout` values:

```text
n, E = near.eff, G = near.gen, S = near.spec, S_ret = heldout.spec
```

Wall time is `summary.json:wall_seconds`. The CSV is intentionally flat: every analysis
script consumes it directly, and no table hard-codes a metric.

## Reused runs

The MEMIT and AlphaEdit rows come from the course experiment's T2 queue. The BetaEdit rows
were run specifically for this component study. All nine use the same probe, checkpoint
grid, and model, which makes the comparison internally consistent.

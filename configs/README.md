# Configurations

Nine YAML files, one per run:

| method | batch sizes | files |
|---|---|---|
| MEMIT | 1, 10, 100 | `t2_memit_bs{1,10,100}_n500.yaml` |
| AlphaEdit | 1, 10, 100 | `t2_alpha_bs{1,10,100}_n500.yaml` |
| BetaEdit | 1, 10, 100 | `comp_beta_bs{1,10,100}_n500.yaml` |

All configurations share:

- model: `${ORTH_MODEL}` — replace with a local `Meta-Llama-3-8B-Instruct` path;
- dataset: CounterFact, `shuffle: false`, first 500 edits;
- checkpoints: `{1, 10, 20, 50, 100, 150, 200, 300, 400, 500}`;
- retention probe: `data/retention_cf_2000.json`;
- one seed (`42`), bf16 weights, one A100-40GB.

The runner contract and external reference trees are described in
[`../docs/EXPERIMENTS.md`](../docs/EXPERIMENTS.md). The placeholders are plain strings:
the harness receives them as-is, so render or edit the YAML before launching.

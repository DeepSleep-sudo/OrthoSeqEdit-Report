# Data

## `comp_curves.csv`

One row per checkpoint. The file is the single source of truth for every number in the
figures and generated tables.

| column | type | meaning |
|---|---|---|
| `method` | string | `MEMIT`, `AlphaEdit`, or `BetaEdit` |
| `orth` | `yes`/`no` | null-space projection enabled |
| `history` | `yes`/`no` | cross-edit key statistics maintained |
| `bs` | int | runner batch size (1, 10, 100) |
| `n` | int | edits applied at this checkpoint |
| `E` | float | efficacy |
| `G` | float | generalization |
| `S` | float | specificity |
| `S_ret` | float | specificity on `retention_cf_2000.json` |
| `run` | string | run identifier |

Nine runs × eight checkpoints = 72 rows. The retention baseline is 0.8667 and the `N*`
threshold is 0.8167.

## `runs.csv`

Maps each run to its wall-clock time and configuration:

```text
run,method,batch,wall_seconds,config
t2_memit_bs1_n500,MEMIT,1,3975,configs/comp/t2_memit_bs1_n500.yaml
...
```

## `retention_cf_2000.json`

Frozen probe used for `S_ret`: 300 CounterFact cases from `case_id >= 2000`, covering 34
relations. The same probe is used for every run.

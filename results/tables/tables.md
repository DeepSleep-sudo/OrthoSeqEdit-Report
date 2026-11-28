# Orthogonal component study

LLaMA-3-8B-Instruct, CounterFact, 500 sequential edits, batch size 1 unless noted.
Retention baseline = 0.8667; $N^*$ threshold = baseline - 0.05.

## Component panel (batch size 1)

| Method | N | Eff. | Gen. | Spe. | S_ret | N* |
|---|---:|---:|---:|---:|---:|---:|
| MEMIT | 100 | 0.710 | 0.850 | 0.830 | 0.860 |  |
| MEMIT | 200 | 0.770 | 0.920 | 0.810 | 0.853 |  |
| MEMIT | 500 | 0.520 | 0.520 | 0.480 | 0.540 | 300 |
| AlphaEdit | 100 | 0.820 | 0.870 | 0.730 | 0.860 |  |
| AlphaEdit | 200 | 0.840 | 0.890 | 0.700 | 0.827 |  |
| AlphaEdit | 500 | 0.840 | 0.910 | 0.730 | 0.820 | 400 |
| BetaEdit | 100 | 0.700 | 0.800 | 0.810 | 0.863 |  |
| BetaEdit | 200 | 0.710 | 0.840 | 0.800 | 0.857 |  |
| BetaEdit | 500 | 0.790 | 0.880 | 0.740 | 0.837 | >500 |

## Batch-size panel (final checkpoint, N = 500)

| Method | bs | Eff. | Gen. | Spe. | wall (s) |
|---|---:|---:|---:|---:|---:|
| MEMIT | 1 | 0.520 | 0.520 | 0.480 | 3975 |
| MEMIT | 10 | 0.480 | 0.460 | 0.510 | 1899 |
| MEMIT | 100 | 0.720 | 0.870 | 0.810 | 1715 |
| AlphaEdit | 1 | 0.840 | 0.910 | 0.730 | 4889 |
| AlphaEdit | 10 | 0.810 | 0.890 | 0.700 | 2243 |
| AlphaEdit | 100 | 0.670 | 0.780 | 0.770 | 1748 |
| BetaEdit | 1 | 0.790 | 0.880 | 0.740 | 4077 |
| BetaEdit | 10 | 0.800 | 0.890 | 0.710 | 4078 |
| BetaEdit | 100 | 0.720 | 0.860 | 0.750 | 3829 |

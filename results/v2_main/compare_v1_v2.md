# v1 vs. v2

Same model and decoding; only the prompt protocol differs. `diff` = v2 minus v1, paired over tasks in common (per-task pass rate over runs), 95% bootstrap CI. If the changes were designed after looking at the v1 errors on these same tasks, the gain is optimistic: it is not a held-out result. Only a comparison on tasks that played no part in the design (a fresh sample) is.

| setup | pass_v1 | pass_v2 | std_runs_v1 | std_runs_v2 | tokens_v1 | tokens_v2 | name_error_v1 | name_error_v2 | plan_had_code_v1 | plan_had_code_v2 | tasks_in_common | diff | ci95_low | ci95_high | wilcoxon_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.467 | 0.550 | 0.058 | 0.000 | 184.000 | 255.500 | 0.000 | 0.000 | nan | nan | 20 | 0.083 | 0.000 | 0.183 | 0.109 |
| B | 0.433 | 0.450 | 0.104 | 0.087 | 763.333 | 779.183 | 0.050 | 0.083 | 0.883 | 0.600 | 20 | 0.017 | -0.100 | 0.133 | 0.676 |
| C | 0.467 | 0.483 | 0.058 | 0.104 | 911.850 | 891.983 | 0.150 | 0.000 | 0.483 | 0.167 | 20 | 0.017 | -0.067 | 0.100 | 0.660 |
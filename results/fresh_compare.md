# v1 vs. v2

Same model and decoding; only the prompt protocol differs. `diff` = v2 minus v1, paired over tasks in common (per-task pass rate over runs), 95% bootstrap CI. If the changes were designed after looking at the v1 errors on these same tasks, the gain is optimistic: it is not a held-out result. Only a comparison on tasks that played no part in the design (a fresh sample) is.

| setup | pass_v1 | pass_v2 | std_runs_v1 | std_runs_v2 | tokens_v1 | tokens_v2 | name_error_v1 | name_error_v2 | plan_had_code_v1 | plan_had_code_v2 | tasks_in_common | diff | ci95_low | ci95_high | wilcoxon_p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.383 | 0.433 | 0.076 | 0.076 | 195.583 | 259.950 | 0.050 | 0.050 | nan | nan | 20 | 0.050 | -0.067 | 0.167 | 0.666 |
| B | 0.383 | 0.483 | 0.029 | 0.076 | 851.867 | 786.133 | 0.067 | 0.050 | 0.950 | 0.750 | 20 | 0.100 | 0.000 | 0.217 | 0.084 |
| C | 0.417 | 0.383 | 0.076 | 0.029 | 968.133 | 918.450 | 0.117 | 0.050 | 0.600 | 0.167 | 20 | -0.033 | -0.233 | 0.167 | 0.670 |
# Results

All runs: model Qwen/Qwen2.5-Coder-1.5B-Instruct, 3 setups (A, B, C) x 20 tasks x 3 runs = 180 records per file.

| Folder | Prompt protocol | Tasks | Notes |
|---|---|---|---|
| `v1_main/` | v1 (first run, the plan) | original 20 | main result of the project |
| `v2_main/` | v2 (revised prompts) | original 20 | includes `compare_v1_v2.md` |
| `fresh_v1/` | v1 | 20 new tasks | validation, tasks not used to design v2 |
| `fresh_v2/` | v2 | 20 new tasks | validation |
| `fresh_compare.md` | | | v1 vs v2 on the new tasks |

Each folder: `raw_results.jsonl` (one record per setup/run/task with plan, code, tokens, times, pass/fail) and
`analysis/` (`results.md`, `tables/`, `figures/`, `qualitative/disagreements.md`).
The v1 file has no `prompt_version`, `plan_had_code` or `plan_empty` fields (added with v2).
Regenerate any analysis: `python main.py analyze --results results/<folder>/raw_results.jsonl`.
Pooled 40-task numbers mentioned in the talk were computed separately from these raw files and are not a stored table.

## Robustness checks and pooled numbers

`python scripts/robustness_checks.py` (needs `statsmodels`) reads the four result folders and writes:

- `robustness_checks.csv`: for 6 task sets (4 runs plus the pooled 40 tasks under v1 and v2) and 3 comparisons (C vs A, C vs B, B vs A):
  mean difference, standard deviation and standard error of the per-task differences, minimum detectable effect at 80% power,
  exact sign-flip permutation p, Holm-adjusted p over all 18 comparisons, and the odds ratio of a clustered logistic regression (GEE, task as cluster).
- `protocol_effect_v2_minus_v1.csv`: effect of the revised prompts per setup, with bootstrap CI and exact p.
- `icc_v1_main.csv`: intraclass correlation within tasks, design effect and effective sample size.

This is where the pooled 40-task numbers of the report come from.


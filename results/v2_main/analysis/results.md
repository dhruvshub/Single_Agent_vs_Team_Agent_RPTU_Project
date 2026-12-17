# Results (auto-generated)

Runs: 3 · tasks: 20 · setups: A, B, C · model: Qwen/Qwen2.5-Coder-1.5B-Instruct

## Summary per setup
| setup | name_error_share | plan_had_code_share | pass_rate_mean | pass_rate_std_across_runs | tasks_solved_in_all_runs | tasks_solved_in_any_run | flaky_task_share | tokens_per_task | prompt_tokens_per_task | completion_tokens_per_task | gpu_seconds_per_task | wall_seconds_per_task | tokens_per_solved_task |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.000 | nan | 0.550 | 0.000 | 10 | 12 | 0.100 | 255.500 | 171.300 | 84.200 | 2.859 | 2.862 | 464.545 |
| B | 0.083 | 0.600 | 0.450 | 0.087 | 5 | 12 | 0.350 | 779.183 | 553.083 | 226.100 | 8.640 | 8.647 | 1731.519 |
| C | 0.000 | 0.167 | 0.483 | 0.104 | 6 | 13 | 0.350 | 891.983 | 633.083 | 258.900 | 9.809 | 9.816 | 1845.483 |

## Q1/Q2: paired comparison of pass rate (per-task mean over runs)
| question | baseline | challenger | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | A | C | -0.067 | -0.233 | 0.100 | 0.323 | 3 | 5 | 12 | 20 |
| Q2: teamwork or just planning? (C vs B) | B | C | 0.033 | -0.083 | 0.150 | 0.587 | 5 | 4 | 11 | 20 |
| Control: effect of planning alone (B vs A) | A | B | -0.100 | -0.317 | 0.117 | 0.263 | 4 | 7 | 9 | 20 |

## Q3: cost of each extra solved task
| comparison | extra_solved_tasks_per_run | extra_tokens_per_run | extra_gpu_seconds_per_run | extra_tokens_per_extra_solved_task | extra_gpu_seconds_per_extra_solved_task | note |
|---|---|---|---|---|---|---|
| C vs A | -1.333 | 12729.667 | 139.008 | nan | nan | no gain in solved tasks -> cost per extra solved task undefined |
| C vs B | 0.667 | 2256.000 | 23.374 | 3384.000 | 35.061 |  |
| B vs A | -2.000 | 10473.667 | 115.634 | nan | nan | no gain in solved tasks -> cost per extra solved task undefined |

## Cost and time differences (paired over tasks)
| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | total_tokens | 636.483 | 603.867 | 673.784 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | total_tokens | 112.800 | 87.383 | 137.118 | 0.000 | 19 | 1 | 0 | 20 |
| Control: effect of planning alone (B vs A) | total_tokens | 523.683 | 485.750 | 564.417 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | gpu_seconds | 6.950 | 6.228 | 7.661 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | gpu_seconds | 1.169 | 0.517 | 1.849 | 0.003 | 16 | 4 | 0 | 20 |
| Control: effect of planning alone (B vs A) | gpu_seconds | 5.782 | 4.951 | 6.641 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | wall_seconds | 6.954 | 6.231 | 7.664 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | wall_seconds | 1.169 | 0.517 | 1.849 | 0.003 | 16 | 4 | 0 | 20 |
| Control: effect of planning alone (B vs A) | wall_seconds | 5.785 | 4.953 | 6.644 | 0.000 | 20 | 0 | 0 | 20 |

## Failure types
| setup | name_error | ok | runtime_error | syntax_error | timeout | wrong_answer |
|---|---|---|---|---|---|---|
| A | 0 | 33 | 0 | 1 | 1 | 25 |
| B | 5 | 27 | 2 | 0 | 0 | 26 |
| C | 0 | 29 | 1 | 0 | 0 | 30 |

_Caveat: with ~20 tasks the tests have little power; read effect sizes and confidence intervals._
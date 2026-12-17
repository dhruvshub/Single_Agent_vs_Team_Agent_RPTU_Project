# Results (auto-generated)

Runs: 3 · tasks: 20 · setups: A, B, C · model: Qwen/Qwen2.5-Coder-1.5B-Instruct

## Summary per setup
| setup | name_error_share | plan_had_code_share | pass_rate_mean | pass_rate_std_across_runs | tasks_solved_in_all_runs | tasks_solved_in_any_run | flaky_task_share | tokens_per_task | prompt_tokens_per_task | completion_tokens_per_task | gpu_seconds_per_task | wall_seconds_per_task | tokens_per_solved_task |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.050 | nan | 0.383 | 0.076 | 6 | 9 | 0.150 | 195.583 | 104.600 | 90.983 | 3.102 | 3.105 | 510.217 |
| B | 0.067 | 0.950 | 0.383 | 0.029 | 6 | 10 | 0.200 | 851.867 | 495.467 | 356.400 | 11.949 | 11.955 | 2222.261 |
| C | 0.117 | 0.600 | 0.417 | 0.076 | 7 | 11 | 0.200 | 968.133 | 552.933 | 415.200 | 14.008 | 14.015 | 2323.520 |

## Q1/Q2: paired comparison of pass rate (per-task mean over runs)
| question | baseline | challenger | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | A | C | 0.033 | -0.133 | 0.200 | 0.670 | 4 | 3 | 13 | 20 |
| Q2: teamwork or just planning? (C vs B) | B | C | 0.033 | -0.183 | 0.233 | 0.796 | 4 | 3 | 13 | 20 |
| Control: effect of planning alone (B vs A) | A | B | 0.000 | -0.150 | 0.167 | 1.000 | 4 | 4 | 12 | 20 |

## Q3: cost of each extra solved task
| comparison | extra_solved_tasks_per_run | extra_tokens_per_run | extra_gpu_seconds_per_run | extra_tokens_per_extra_solved_task | extra_gpu_seconds_per_extra_solved_task | note |
|---|---|---|---|---|---|---|
| C vs A | 0.667 | 15451.000 | 218.130 | 23176.500 | 327.195 |  |
| C vs B | 0.667 | 2325.333 | 41.189 | 3488.000 | 61.784 |  |
| B vs A | 0.000 | 13125.667 | 176.941 | nan | nan | no gain in solved tasks -> cost per extra solved task undefined |

## Cost and time differences (paired over tasks)
| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | total_tokens | 772.550 | 713.381 | 827.050 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | total_tokens | 116.267 | 48.300 | 186.135 | 0.006 | 15 | 5 | 0 | 20 |
| Control: effect of planning alone (B vs A) | total_tokens | 656.283 | 586.615 | 733.168 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | gpu_seconds | 10.907 | 9.826 | 11.928 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | gpu_seconds | 2.059 | 0.764 | 3.355 | 0.009 | 15 | 5 | 0 | 20 |
| Control: effect of planning alone (B vs A) | gpu_seconds | 8.847 | 7.565 | 10.266 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | wall_seconds | 10.910 | 9.829 | 11.931 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | wall_seconds | 2.060 | 0.764 | 3.355 | 0.009 | 15 | 5 | 0 | 20 |
| Control: effect of planning alone (B vs A) | wall_seconds | 8.850 | 7.568 | 10.269 | 0.000 | 20 | 0 | 0 | 20 |

## Failure types
| setup | name_error | ok | runtime_error | timeout | wrong_answer |
|---|---|---|---|---|---|
| A | 3 | 23 | 2 | 0 | 32 |
| B | 4 | 23 | 1 | 0 | 32 |
| C | 7 | 25 | 2 | 1 | 25 |

_Caveat: with ~20 tasks the tests have little power; read effect sizes and confidence intervals._
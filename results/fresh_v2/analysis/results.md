# Results (auto-generated)

Runs: 3 · tasks: 20 · setups: A, B, C · model: Qwen/Qwen2.5-Coder-1.5B-Instruct

## Summary per setup
| setup | name_error_share | plan_had_code_share | pass_rate_mean | pass_rate_std_across_runs | tasks_solved_in_all_runs | tasks_solved_in_any_run | flaky_task_share | tokens_per_task | prompt_tokens_per_task | completion_tokens_per_task | gpu_seconds_per_task | wall_seconds_per_task | tokens_per_solved_task |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.050 | nan | 0.433 | 0.076 | 5 | 12 | 0.350 | 259.950 | 163.450 | 96.500 | 3.262 | 3.266 | 599.885 |
| B | 0.050 | 0.750 | 0.483 | 0.076 | 8 | 13 | 0.250 | 786.133 | 529.683 | 256.450 | 9.716 | 9.723 | 1626.483 |
| C | 0.050 | 0.167 | 0.383 | 0.029 | 6 | 10 | 0.200 | 918.450 | 634.700 | 283.750 | 10.480 | 10.487 | 2395.957 |

## Q1/Q2: paired comparison of pass rate (per-task mean over runs)
| question | baseline | challenger | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | A | C | -0.050 | -0.167 | 0.067 | 0.490 | 3 | 4 | 13 | 20 |
| Q2: teamwork or just planning? (C vs B) | B | C | -0.100 | -0.217 | -0.017 | 0.066 | 0 | 4 | 16 | 20 |
| Control: effect of planning alone (B vs A) | A | B | 0.050 | -0.083 | 0.167 | 0.305 | 6 | 3 | 11 | 20 |

## Q3: cost of each extra solved task
| comparison | extra_solved_tasks_per_run | extra_tokens_per_run | extra_gpu_seconds_per_run | extra_tokens_per_extra_solved_task | extra_gpu_seconds_per_extra_solved_task | note |
|---|---|---|---|---|---|---|
| C vs A | -1.000 | 13170.000 | 144.363 | nan | nan | no gain in solved tasks -> cost per extra solved task undefined |
| C vs B | -2.000 | 2646.333 | 15.277 | nan | nan | no gain in solved tasks -> cost per extra solved task undefined |
| B vs A | 1.000 | 10523.667 | 129.086 | 10523.667 | 129.086 |  |

## Cost and time differences (paired over tasks)
| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | total_tokens | 658.500 | 601.433 | 716.367 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | total_tokens | 132.317 | 81.482 | 183.533 | 0.001 | 18 | 2 | 0 | 20 |
| Control: effect of planning alone (B vs A) | total_tokens | 526.183 | 472.216 | 590.850 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | gpu_seconds | 7.218 | 6.197 | 8.235 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | gpu_seconds | 0.764 | -0.500 | 1.893 | 0.064 | 14 | 6 | 0 | 20 |
| Control: effect of planning alone (B vs A) | gpu_seconds | 6.454 | 5.167 | 8.007 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | wall_seconds | 7.221 | 6.200 | 8.238 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | wall_seconds | 0.764 | -0.500 | 1.893 | 0.064 | 14 | 6 | 0 | 20 |
| Control: effect of planning alone (B vs A) | wall_seconds | 6.457 | 5.170 | 8.011 | 0.000 | 20 | 0 | 0 | 20 |

## Failure types
| setup | name_error | ok | runtime_error | timeout | wrong_answer |
|---|---|---|---|---|---|
| A | 3 | 26 | 1 | 0 | 30 |
| B | 3 | 29 | 0 | 2 | 26 |
| C | 3 | 23 | 1 | 1 | 32 |

_Caveat: with ~20 tasks the tests have little power; read effect sizes and confidence intervals._
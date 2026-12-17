# Results (auto-generated)

Runs: 3 · tasks: 20 · setups: A, B, C · model: Qwen/Qwen2.5-Coder-1.5B-Instruct

## Summary per setup
| setup | pass_rate_mean | pass_rate_std_across_runs | tasks_solved_in_all_runs | tasks_solved_in_any_run | flaky_task_share | tokens_per_task | prompt_tokens_per_task | completion_tokens_per_task | gpu_seconds_per_task | wall_seconds_per_task | tokens_per_solved_task |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.467 | 0.058 | 8 | 11 | 0.150 | 184.000 | 108.600 | 75.400 | 2.887 | 2.891 | 394.286 |
| B | 0.433 | 0.104 | 4 | 13 | 0.450 | 763.333 | 471.517 | 291.817 | 10.902 | 10.909 | 1761.538 |
| C | 0.467 | 0.058 | 5 | 12 | 0.350 | 911.850 | 539.517 | 372.333 | 13.864 | 13.871 | 1953.964 |

## Q1/Q2: paired comparison of pass rate (per-task mean over runs)
| question | baseline | challenger | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | A | C | -0.000 | -0.217 | 0.217 | 0.838 | 5 | 5 | 10 | 20 |
| Q2: teamwork or just planning? (C vs B) | B | C | 0.033 | -0.100 | 0.167 | 0.679 | 6 | 4 | 10 | 20 |
| Control: effect of planning alone (B vs A) | A | B | -0.033 | -0.200 | 0.133 | 0.339 | 4 | 5 | 11 | 20 |

## Q3: cost of each extra solved task
| comparison | extra_solved_tasks_per_run | extra_tokens_per_run | extra_gpu_seconds_per_run | extra_tokens_per_extra_solved_task | extra_gpu_seconds_per_extra_solved_task | note |
|---|---|---|---|---|---|---|
| C vs A | 0.000 | 14557.000 | 219.540 | nan | nan | no gain in solved tasks -> cost per extra solved task undefined |
| C vs B | 0.667 | 2970.333 | 59.232 | 4455.500 | 88.848 |  |
| B vs A | -0.667 | 11586.667 | 160.307 | nan | nan | no gain in solved tasks -> cost per extra solved task undefined |

## Cost and time differences (paired over tasks)
| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | total_tokens | 727.850 | 685.432 | 768.951 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | total_tokens | 148.517 | 83.066 | 215.383 | 0.000 | 16 | 4 | 0 | 20 |
| Control: effect of planning alone (B vs A) | total_tokens | 579.333 | 534.296 | 623.250 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | gpu_seconds | 10.977 | 10.059 | 11.884 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | gpu_seconds | 2.962 | 1.525 | 4.419 | 0.001 | 15 | 5 | 0 | 20 |
| Control: effect of planning alone (B vs A) | gpu_seconds | 8.015 | 7.118 | 8.929 | 0.000 | 20 | 0 | 0 | 20 |

| question | metric | mean_diff | ci95_low | ci95_high | wilcoxon_p | tasks_better | tasks_worse | tasks_tied | n_tasks |
|---|---|---|---|---|---|---|---|---|---|
| Q1: does the team solve more than a solo agent? (C vs A) | wall_seconds | 10.980 | 10.062 | 11.887 | 0.000 | 20 | 0 | 0 | 20 |
| Q2: teamwork or just planning? (C vs B) | wall_seconds | 2.962 | 1.525 | 4.419 | 0.001 | 15 | 5 | 0 | 20 |
| Control: effect of planning alone (B vs A) | wall_seconds | 8.018 | 7.121 | 8.931 | 0.000 | 20 | 0 | 0 | 20 |

## Failure types
| setup | ok | runtime_error | timeout | wrong_answer |
|---|---|---|---|---|
| A | 28 | 0 | 1 | 31 |
| B | 26 | 3 | 0 | 31 |
| C | 28 | 9 | 0 | 23 |

_Caveat: with ~20 tasks the tests have little power; read effect sizes and confidence intervals._
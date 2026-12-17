"""Paired statistics on the task level (n = number of tasks, e.g. 20).

Per task we average the pass indicator over the runs, then compare setups on the
same tasks. With 20 tasks the power is low: report effect sizes and confidence
intervals, and treat p-values as a rough guide, not a verdict.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from .metrics import per_task_table


def _paired(a: np.ndarray, b: np.ndarray, n_boot: int = 10_000, seed: int = 0) -> dict:
    d = b - a
    rng = np.random.default_rng(seed)
    boots = rng.choice(d, size=(n_boot, len(d)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    if np.allclose(d, 0):
        p = 1.0
    else:
        try:
            p = float(stats.wilcoxon(d, zero_method="wilcox").pvalue)
        except ValueError:
            p = float("nan")
    return {
        "mean_diff": round(float(d.mean()), 12) + 0.0, "ci95_low": float(lo) + 0.0, "ci95_high": float(hi) + 0.0,
        "wilcoxon_p": p,
        "tasks_better": int((d > 0).sum()), "tasks_worse": int((d < 0).sum()),
        "tasks_tied": int((d == 0).sum()), "n_tasks": len(d),
    }


QUESTIONS = {
    ("A", "C"): "Q1: does the team solve more than a solo agent? (C vs A)",
    ("B", "C"): "Q2: teamwork or just planning? (C vs B)",
    ("A", "B"): "Control: effect of planning alone (B vs A)",
}


def compare_pass_rates(df: pd.DataFrame) -> pd.DataFrame:
    wide = per_task_table(df)
    rows = []
    for (base, other), label in QUESTIONS.items():
        if base in wide.columns and other in wide.columns:
            r = _paired(wide[base].to_numpy(), wide[other].to_numpy())
            rows.append({"question": label, "baseline": base, "challenger": other, **r})
    return pd.DataFrame(rows)


def compare_cost(df: pd.DataFrame, column: str = "total_tokens") -> pd.DataFrame:
    wide = df.pivot_table(index="task_id", columns="setup", values=column, aggfunc="mean", observed=True)
    rows = []
    for (base, other), label in QUESTIONS.items():
        if base in wide.columns and other in wide.columns:
            r = _paired(wide[base].to_numpy(), wide[other].to_numpy())
            rows.append({"question": label, "metric": column, **r})
    return pd.DataFrame(rows)

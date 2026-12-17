"""Descriptive metrics: pass rate, cost, run time, variance."""
from __future__ import annotations

import numpy as np
import pandas as pd


def per_run_table(df: pd.DataFrame) -> pd.DataFrame:
    """One row per (setup, run): pass rate and totals."""
    g = df.groupby(["setup", "run"], observed=True)
    return g.agg(
        pass_rate=("passed", "mean"), solved=("passed", "sum"),
        total_tokens=("total_tokens", "sum"), gpu_seconds=("gpu_seconds", "sum"),
        wall_seconds=("wall_seconds", "sum"),
    ).reset_index()


def per_task_table(df: pd.DataFrame) -> pd.DataFrame:
    """Pass rate over runs for every (task, setup) -> wide table."""
    wide = df.pivot_table(index="task_id", columns="setup", values="passed",
                          aggfunc="mean", observed=True)
    # plain string columns: a CategoricalIndex breaks .join()/slicing on pandas 2.x
    wide.columns = wide.columns.astype(str)
    return wide


def summary_table(df: pd.DataFrame) -> pd.DataFrame:
    runs = per_run_table(df)
    rows = []
    for s, r in runs.groupby("setup", observed=True):
        d = df[df["setup"] == s]
        by_task = d.groupby("task_id")["passed"]
        flips = by_task.apply(lambda x: 0 < x.sum() < len(x)).mean()
        name_err = (d["error_type"] == "name_error") | d["error_msg"].fillna("").str.startswith("NameError")
        if str(s) == "A":
            plan_code = np.nan  # no planning step
        elif "plan_had_code" in d:
            plan_code = d["plan_had_code"].astype(bool).mean()
        else:  # v1 files: the raw plan was stored, so look for a code fence
            plan_code = d["plan"].fillna("").str.contains("```", regex=False).mean()
        rows.append({
            "setup": s,
            "name_error_share": name_err.mean(),
            "plan_had_code_share": plan_code,
            "pass_rate_mean": r["pass_rate"].mean(),
            "pass_rate_std_across_runs": r["pass_rate"].std(ddof=1) if len(r) > 1 else np.nan,
            "tasks_solved_in_all_runs": int(by_task.all().sum()),
            "tasks_solved_in_any_run": int(by_task.any().sum()),
            "flaky_task_share": flips,
            "tokens_per_task": d["total_tokens"].mean(),
            "prompt_tokens_per_task": d["prompt_tokens"].mean(),
            "completion_tokens_per_task": d["completion_tokens"].mean(),
            "gpu_seconds_per_task": d["gpu_seconds"].mean(),
            "wall_seconds_per_task": d["wall_seconds"].mean(),
            "tokens_per_solved_task": d["total_tokens"].sum() / max(int(d["passed"].sum()), 1),
        })
    return pd.DataFrame(rows)


def incremental_cost(df: pd.DataFrame, baseline: str, challenger: str) -> dict:
    """Q3: what does each EXTRA solved task cost? Averaged over runs."""
    runs = per_run_table(df)
    b = runs[runs["setup"] == baseline].mean(numeric_only=True)
    c = runs[runs["setup"] == challenger].mean(numeric_only=True)
    d_solved = c["solved"] - b["solved"]
    d_tokens = c["total_tokens"] - b["total_tokens"]
    d_gpu = c["gpu_seconds"] - b["gpu_seconds"]
    ok = d_solved > 0
    return {
        "comparison": f"{challenger} vs {baseline}",
        "extra_solved_tasks_per_run": d_solved,
        "extra_tokens_per_run": d_tokens,
        "extra_gpu_seconds_per_run": d_gpu,
        "extra_tokens_per_extra_solved_task": d_tokens / d_solved if ok else np.nan,
        "extra_gpu_seconds_per_extra_solved_task": d_gpu / d_solved if ok else np.nan,
        "note": "" if ok else "no gain in solved tasks -> cost per extra solved task undefined",
    }


def error_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    t = df.pivot_table(index="setup", columns="error_type", values="task_id",
                       aggfunc="count", fill_value=0, observed=True)
    return t

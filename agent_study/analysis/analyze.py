"""Orchestrates all analysis outputs into one directory."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..data.mbpp import load_tasks
from . import metrics, plots, qualitative, stats
from .load import load_results


def df_to_md(df: pd.DataFrame, floatfmt: str = "{:.3f}") -> str:
    d = df.reset_index() if df.index.name or isinstance(df.index, pd.MultiIndex) else df
    cols = [str(c) for c in d.columns]
    fmt = lambda v: floatfmt.format(v) if isinstance(v, float) else str(v)
    rows = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    rows += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in d.itertuples(index=False)]
    return "\n".join(rows)


def run_analysis(results_path: Path, out_dir: Path, tasks_path: Path | None = None,
                 min_spread: float = 0.5) -> dict:
    out_dir = Path(out_dir)
    (out_dir / "tables").mkdir(parents=True, exist_ok=True)
    df = load_results(Path(results_path))
    tasks = load_tasks(tasks_path) if tasks_path and Path(tasks_path).exists() else None

    summary = metrics.summary_table(df)
    runs = metrics.per_run_table(df)
    pass_cmp = stats.compare_pass_rates(df)
    tok_cmp = stats.compare_cost(df, "total_tokens")
    gpu_cmp = stats.compare_cost(df, "gpu_seconds")
    wall_cmp = stats.compare_cost(df, "wall_seconds")
    inc = pd.DataFrame([metrics.incremental_cost(df, b, c)
                        for b, c in [("A", "C"), ("B", "C"), ("A", "B")]
                        if {b, c} <= set(df["setup"].astype(str))])
    errs = metrics.error_breakdown(df)

    tables = {"summary": summary, "per_run": runs, "stats_pass_rate": pass_cmp,
              "stats_tokens": tok_cmp, "stats_gpu_seconds": gpu_cmp, "stats_wall_seconds": wall_cmp,
              "incremental_cost": inc, "error_breakdown": errs,
              "per_task_pass_rate": metrics.per_task_table(df)}
    for name, t in tables.items():
        t.to_csv(out_dir / "tables" / f"{name}.csv", index=True if name in ("error_breakdown", "per_task_pass_rate") else False)

    md = ["# Results (auto-generated)", "",
          f"Runs: {df['run'].nunique()} · tasks: {df['task_id'].nunique()} · "
          f"setups: {', '.join(map(str, df['setup'].cat.categories))} · model: {df['model'].iloc[0]}", "",
          "## Summary per setup", df_to_md(summary), "",
          "## Q1/Q2: paired comparison of pass rate (per-task mean over runs)", df_to_md(pass_cmp), "",
          "## Q3: cost of each extra solved task", df_to_md(inc), "",
          "## Cost and time differences (paired over tasks)", df_to_md(tok_cmp), "", df_to_md(gpu_cmp), "",
          df_to_md(wall_cmp), "", "## Failure types", df_to_md(errs), "",
          "_Caveat: with ~20 tasks the tests have little power; read effect sizes and confidence intervals._"]
    (out_dir / "results.md").write_text("\n".join(md), encoding="utf-8")

    plots.make_all(df, out_dir / "figures")
    dis = qualitative.write_disagreements(df, tasks, out_dir / "qualitative" / "disagreements.md", min_spread)
    return {"summary": summary, "pass_cmp": pass_cmp, "incremental": inc, "disagreements": dis}

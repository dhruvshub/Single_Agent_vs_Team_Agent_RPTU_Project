"""Find tasks where the setups disagree and dump plans, code and errors side by side
so you can read them and explain WHY (this is the qualitative part of the report)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .metrics import per_task_table


def disagreement_tasks(df: pd.DataFrame, min_spread: float = 0.5, top_k: int = 8) -> pd.DataFrame:
    wide = per_task_table(df)
    spread = (wide.max(axis=1) - wide.min(axis=1)).rename("spread")
    out = wide.join(spread)
    return out[out["spread"] >= min_spread].sort_values("spread", ascending=False).head(top_k)


def _clip(s: str, n_lines: int = 35) -> str:
    lines = (s or "").splitlines()
    return "\n".join(lines[:n_lines]) + ("\n... (truncated)" if len(lines) > n_lines else "")


def write_disagreements(df: pd.DataFrame, tasks: list[dict] | None, out_path: Path,
                        min_spread: float = 0.5, top_k: int = 8) -> pd.DataFrame:
    dis = disagreement_tasks(df, min_spread, top_k)
    text_by_id = {t["task_id"]: t["text"] for t in (tasks or [])}
    lines = ["# Tasks where the setups disagree", "",
             f"Selected: pass-rate spread across setups >= {min_spread} (max {top_k}). "
             "For each task: one representative run per setup. Add your own diagnosis under each task.", ""]
    if dis.empty:
        lines.append("_No task reaches the spread threshold. Lower `--min-spread` or say so in the report._")
    for tid, row in dis.iterrows():
        lines += [f"## Task {tid}", "", f"> {text_by_id.get(tid, '(task text not loaded)')}", "",
                  "Pass rate over runs: " + ", ".join(f"{c}={row[c]:.2f}" for c in dis.columns if c != "spread"), ""]
        # representative run: the first run in which this task's outcome differs between setups, else run 0
        sub = df[df["task_id"] == tid]
        piv = sub.pivot_table(index="run", columns="setup", values="passed", aggfunc="first", observed=True)
        differing = piv[piv.nunique(axis=1) > 1]
        run = int(differing.index[0]) if len(differing) else int(piv.index[0])
        lines.append(f"Representative run: {run}\n")
        for s in sub["setup"].cat.categories:
            r = sub[(sub["setup"] == s) & (sub["run"] == run)]
            if r.empty:
                continue
            r = r.iloc[0]
            lines += [f"### Setup {s} -> {'PASS' if r['passed'] else 'FAIL (' + r['error_type'] + ')'}", ""]
            if r["plan"]:
                lines += ["Plan:", "```text", _clip(r["plan"], 15), "```", ""]
            lines += ["Code:", "```python", _clip(r["code"]), "```", ""]
            if not r["passed"] and r["error_msg"]:
                lines += [f"Error: `{r['error_msg']}`", ""]
        lines += ["**Diagnosis (fill in):** _what did the plan get right/wrong? did the coder follow it?_", ""]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return dis

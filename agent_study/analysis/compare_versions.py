"""Compare two result files of the SAME tasks and model, e.g. prompt protocol v1 vs. v2."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .analyze import df_to_md
from .load import load_results
from .stats import _paired


def _name_err(d: pd.DataFrame) -> float:
    return float(((d["error_type"] == "name_error") | d["error_msg"].fillna("").str.startswith("NameError")).mean())


def _plan_code(d: pd.DataFrame, setup: str) -> float:
    if setup == "A":
        return np.nan
    if "plan_had_code" in d:
        return float(d["plan_had_code"].astype(bool).mean())
    return float(d["plan"].fillna("").str.contains("```", regex=False).mean())


def compare_versions(v1_path: Path, v2_path: Path, label1: str = "v1", label2: str = "v2"):
    d1, d2 = load_results(Path(v1_path)), load_results(Path(v2_path))
    rows = []
    for s in [x for x in "ABC" if x in set(d1["setup"].astype(str)) and x in set(d2["setup"].astype(str))]:
        a, b = d1[d1["setup"].astype(str) == s], d2[d2["setup"].astype(str) == s]
        ra, rb = a.groupby("run")["passed"].mean(), b.groupby("run")["passed"].mean()
        wa, wb = a.groupby("task_id")["passed"].mean(), b.groupby("task_id")["passed"].mean()
        common = wa.index.intersection(wb.index)
        row = {
            "setup": s,
            f"pass_{label1}": ra.mean(), f"pass_{label2}": rb.mean(),
            f"std_runs_{label1}": ra.std(ddof=1), f"std_runs_{label2}": rb.std(ddof=1),
            f"tokens_{label1}": a["total_tokens"].mean(), f"tokens_{label2}": b["total_tokens"].mean(),
            f"name_error_{label1}": _name_err(a), f"name_error_{label2}": _name_err(b),
            f"plan_had_code_{label1}": _plan_code(a, s), f"plan_had_code_{label2}": _plan_code(b, s),
            "tasks_in_common": len(common),
        }
        if len(common) >= 5:
            r = _paired(wa.loc[common].to_numpy(), wb.loc[common].to_numpy())
            row.update({"diff": r["mean_diff"], "ci95_low": r["ci95_low"], "ci95_high": r["ci95_high"],
                        "wilcoxon_p": r["wilcoxon_p"]})
        rows.append(row)
    return pd.DataFrame(rows)


def write_comparison(v1_path: Path, v2_path: Path, out_path: Path, label1: str = "v1", label2: str = "v2"):
    df = compare_versions(v1_path, v2_path, label1, label2)
    md = [f"# {label1} vs. {label2}", "",
          f"Same model and decoding; only the prompt protocol differs. `diff` = {label2} minus {label1}, paired over "
          "tasks in common (per-task pass rate over runs), 95% bootstrap CI. If the changes were designed after looking at "
          f"the {label1} errors on these same tasks, the gain is optimistic: it is not a held-out result. Only a "
          "comparison on tasks that played no part in the design (a fresh sample) is.", "", df_to_md(df)]
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(md), encoding="utf-8")
    return df

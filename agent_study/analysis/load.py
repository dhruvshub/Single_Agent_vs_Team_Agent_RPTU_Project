from __future__ import annotations

import warnings
from pathlib import Path

import pandas as pd

from ..config import SETUP_IDS


def load_results(path: Path) -> pd.DataFrame:
    df = pd.read_json(path, lines=True)
    df = df.drop_duplicates(subset=["setup", "run", "task_id"], keep="last")
    df["passed"] = df["passed"].astype(bool)
    # completeness check: every setup should have every (run, task) pair
    n_expected = df["run"].nunique() * df["task_id"].nunique()
    for s, g in df.groupby("setup"):
        if len(g) != n_expected:
            warnings.warn(f"Setup {s}: {len(g)} of {n_expected} results present (incomplete run?)")
    df["setup"] = pd.Categorical(df["setup"], categories=[s for s in SETUP_IDS if s in set(df["setup"])], ordered=True)
    return df

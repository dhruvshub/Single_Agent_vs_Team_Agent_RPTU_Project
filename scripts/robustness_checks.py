"""Robustness checks for the pass-rate comparisons (run from the repository root).

    python scripts/robustness_checks.py            # reads results/<v1_main|v2_main|fresh_v1|fresh_v2>/raw_results.jsonl

Adds to the paired bootstrap / Wilcoxon analysis of `main.py analyze`:
  1. exact sign-flip permutation test on the per-task differences (no distributional assumption, handles ties)
  2. Holm correction over all 18 comparisons (6 task sets x 3 pairs)
  3. logistic regression on the run-level outcomes, GEE with exchangeable correlation clustered on task
     (cluster-robust, bias-reduced covariance) -> odds ratio with 95% CI
  4. standard error of the paired difference and the minimum detectable effect at 80% power
  5. intraclass correlation of the pass indicator within tasks (how little 3 runs add over 1)
Also gives the pooled 40-task numbers (original 20 + new 20 tasks) quoted in the report.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

SETS = {"v1, original 20": ["v1_main"], "v2, original 20": ["v2_main"], "v1, new 20": ["fresh_v1"],
        "v2, new 20": ["fresh_v2"], "v1, pooled 40": ["v1_main", "fresh_v1"], "v2, pooled 40": ["v2_main", "fresh_v2"]}
PAIRS = [("A", "C", "C vs A (Q1)"), ("B", "C", "C vs B (Q2)"), ("A", "B", "B vs A (planning)")]
Z = 1.959964 + 0.841621  # alpha = 0.05 two-sided, power 80%


def load(root: Path, folders: list[str]) -> pd.DataFrame:
    df = pd.concat([pd.read_json(root / f / "raw_results.jsonl", lines=True) for f in folders], ignore_index=True)
    df["setup"] = df["setup"].astype(str)
    df["passed"] = df["passed"].astype(bool)
    return df


def signflip_p(d: np.ndarray, n_mc: int = 400_000, seed: int = 0) -> float:
    """Two-sided exact sign-flip permutation test of mean(d) = 0 (Monte Carlo if > 22 non-zero differences)."""
    nz = np.abs(d[~np.isclose(d, 0)])
    k = len(nz)
    if k == 0:
        return 1.0
    obs = abs(float(np.sum(np.sign(d[~np.isclose(d, 0)]) * nz)))
    if k > 22:
        rng = np.random.default_rng(seed)
        sums = np.abs(rng.choice([-1.0, 1.0], size=(n_mc, k)) @ nz)
        return float((np.sum(sums >= obs - 1e-9) + 1) / (n_mc + 1))
    hits, total, chunk = 0, 2 ** k, 2 ** 16
    bits = np.arange(k)
    for start in range(0, total, chunk):
        idx = np.arange(start, min(start + chunk, total))
        signs = ((idx[:, None] >> bits) & 1) * 2.0 - 1.0
        hits += int(np.sum(np.abs(signs @ nz) >= obs - 1e-9))
    return hits / total


def gee_odds_ratio(df: pd.DataFrame, a: str, b: str):
    sub = df[df["setup"].isin([a, b])].copy()
    sub["x"] = (sub["setup"] == b).astype(float)
    try:
        fit = sm.GEE(sub["passed"].astype(float), sm.add_constant(sub[["x"]]), groups=sub["task_id"],
                     family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit(cov_type="bias_reduced")
        lo, hi = np.exp(fit.conf_int().loc["x"])
        return float(np.exp(fit.params["x"])), float(lo), float(hi), float(fit.pvalues["x"])
    except Exception:  # e.g. perfect separation
        return (np.nan,) * 4


def boot_ci(d: np.ndarray, n_boot: int = 10_000, seed: int = 0):
    rng = np.random.default_rng(seed)
    means = rng.choice(d, size=(n_boot, len(d)), replace=True).mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo) + 0.0, float(hi) + 0.0


def holm(p: np.ndarray) -> np.ndarray:
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def icc1(d: pd.DataFrame) -> float:
    g = d.groupby("task_id")["passed"]
    k, m = g.ngroups, len(d) / g.ngroups
    grand = d["passed"].mean()
    msb = m * ((g.mean() - grand) ** 2).sum() / (k - 1)
    msw = ((d["passed"] - g.transform("mean")) ** 2).sum() / (len(d) - k)
    return float((msb - msw) / (msb + (m - 1) * msw))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    root = Path(a.results)
    rows = []
    for label, folders in SETS.items():
        df = load(root, folders)
        wide = df.pivot_table(index="task_id", columns="setup", values="passed", aggfunc="mean")
        for x, y, name in PAIRS:
            d = (wide[y] - wide[x]).to_numpy()
            n = len(d)
            sd = float(d.std(ddof=1))
            se = sd / np.sqrt(n)
            orr, lo, hi, pg = gee_odds_ratio(df, x, y)
            rows.append({"task_set": label, "comparison": name, "n_tasks": n, "mean_diff": round(float(d.mean()), 12) + 0.0,
                         "sd_task_diff": sd, "se": se, "mde_80pct_power": Z * se, "perm_p": signflip_p(d),
                         "gee_or": orr, "gee_or_low": lo, "gee_or_high": hi, "gee_p": pg})
    res = pd.DataFrame(rows)
    res["perm_p_holm_all18"] = holm(res["perm_p"].to_numpy())
    out = Path(a.out) if a.out else root
    out.mkdir(parents=True, exist_ok=True)
    res.to_csv(out / "robustness_checks.csv", index=False)

    # effect of the revised protocol (v2 minus v1), per setup; only the "new 20" column is held out
    eff = []
    for label, (f1, f2) in {"original 20 (tuned on)": (["v1_main"], ["v2_main"]), "new 20 (held out)": (["fresh_v1"], ["fresh_v2"]),
                            "pooled 40": (["v1_main", "fresh_v1"], ["v2_main", "fresh_v2"])}.items():
        w1 = load(root, f1).pivot_table(index="task_id", columns="setup", values="passed", aggfunc="mean")
        w2 = load(root, f2).pivot_table(index="task_id", columns="setup", values="passed", aggfunc="mean")
        for s_ in "ABC":
            d = (w2[s_] - w1[s_]).to_numpy()
            lo, hi = boot_ci(d)
            eff.append({"task_set": label, "setup": s_, "diff_v2_minus_v1": round(float(d.mean()), 12) + 0.0,
                        "ci_low": lo, "ci_high": hi, "perm_p": signflip_p(d)})
    eff = pd.DataFrame(eff)
    eff.to_csv(out / "protocol_effect_v2_minus_v1.csv", index=False)

    icc_rows = []
    d1 = load(root, ["v1_main"])
    for s in "ABC":
        ic = icc1(d1[d1["setup"] == s])
        de = 1 + (3 - 1) * ic
        icc_rows.append({"setup": s, "icc": ic, "design_effect": de, "effective_n_of_60": 60 / de})
    icc = pd.DataFrame(icc_rows)
    icc.to_csv(out / "icc_v1_main.csv", index=False)
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(res.round(3).to_string(index=False))
    print("\nv2 minus v1:"); print(eff.round(3).to_string(index=False))
    print("\nICC (v1, original 20 tasks, 3 runs per task):")
    print(icc.round(3).to_string(index=False))
    print(f"\nsmallest Holm-adjusted p over all 18 comparisons: {res['perm_p_holm_all18'].min():.3f}")


if __name__ == "__main__":
    main()

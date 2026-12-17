from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ..config import SETUP_NAMES
from .metrics import per_run_table, per_task_table

COLORS = {"A": "#4C78A8", "B": "#F58518", "C": "#54A24B"}


def _label(s):
    return SETUP_NAMES.get(str(s), str(s))


def plot_pass_rate(df, out: Path):
    runs = per_run_table(df)
    fig, ax = plt.subplots(figsize=(6, 4))
    for i, (s, g) in enumerate(runs.groupby("setup", observed=True)):
        ax.bar(i, g["pass_rate"].mean(), yerr=g["pass_rate"].std(ddof=1) if len(g) > 1 else 0,
               color=COLORS[str(s)], capsize=5, alpha=0.85)
        ax.scatter(np.full(len(g), i), g["pass_rate"], color="black", s=18, zorder=3)
    ax.set_xticks(range(runs["setup"].nunique()))
    ax.set_xticklabels([_label(s) for s in runs["setup"].cat.categories if s in set(runs["setup"])], rotation=10)
    ax.set_ylabel("pass rate (all MBPP tests)")
    ax.set_ylim(0, 1)
    ax.set_title("Pass rate (bar = mean, whisker = std across runs, dots = runs)")
    fig.tight_layout(); fig.savefig(out, dpi=150); plt.close(fig)


def plot_cost_vs_accuracy(df, out: Path):
    runs = per_run_table(df)
    fig, ax = plt.subplots(figsize=(6, 4))
    for s, g in runs.groupby("setup", observed=True):
        ax.scatter(g["total_tokens"], g["pass_rate"], color=COLORS[str(s)], label=_label(s), s=50)
        ax.scatter(g["total_tokens"].mean(), g["pass_rate"].mean(), color=COLORS[str(s)],
                   marker="X", s=140, edgecolor="black")
    ax.set_xlabel("total tokens per run (all tasks)")
    ax.set_ylabel("pass rate")
    ax.set_title("Cost vs. accuracy (X = mean of runs)")
    ax.legend(); fig.tight_layout(); fig.savefig(out, dpi=150); plt.close(fig)


def plot_runtime(df, out: Path):
    cats = [s for s in df["setup"].cat.categories if s in set(df["setup"])]
    fig, ax = plt.subplots(figsize=(6, 4))
    data = [df[df["setup"] == s]["wall_seconds"] for s in cats]
    bp = ax.boxplot(data, patch_artist=True)
    for patch, s in zip(bp["boxes"], cats):
        patch.set_facecolor(COLORS[str(s)])
    ax.set_xticklabels([_label(s) for s in cats], rotation=10)
    ax.set_ylabel("generation time per task (s)")
    ax.set_title("Run time per task")
    fig.tight_layout(); fig.savefig(out, dpi=150); plt.close(fig)


def plot_task_heatmap(df, out: Path):
    wide = per_task_table(df)
    fig, ax = plt.subplots(figsize=(4.5, max(3, 0.28 * len(wide) + 1)))
    im = ax.imshow(wide.to_numpy(), aspect="auto", cmap="RdYlGn", vmin=0, vmax=1)
    ax.set_xticks(range(wide.shape[1])); ax.set_xticklabels([str(c) for c in wide.columns])
    ax.set_yticks(range(wide.shape[0])); ax.set_yticklabels(wide.index)
    ax.set_xlabel("setup"); ax.set_ylabel("MBPP task id")
    ax.set_title("Per-task pass rate over runs")
    fig.colorbar(im, ax=ax, fraction=0.05)
    fig.tight_layout(); fig.savefig(out, dpi=150); plt.close(fig)


def make_all(df, fig_dir: Path):
    fig_dir.mkdir(parents=True, exist_ok=True)
    plot_pass_rate(df, fig_dir / "pass_rate.png")
    plot_cost_vs_accuracy(df, fig_dir / "cost_vs_accuracy.png")
    plot_runtime(df, fig_dir / "runtime.png")
    plot_task_heatmap(df, fig_dir / "task_heatmap.png")

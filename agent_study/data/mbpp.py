"""MBPP loading, sampling and (offline) caching.

`prepare` is run once and writes the sampled tasks to a plain JSONL file, so every run
uses exactly the same tasks.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

FIELDS = ("task_id", "text", "code", "test_list", "test_setup_code")


def download_mbpp_split(split: str = "test") -> list[dict]:
    from datasets import load_dataset  # lazy: only needed for `prepare`

    ds = load_dataset("google-research-datasets/mbpp", "full", split=split)
    return [{k: row[k] for k in FIELDS} for row in ds]


def sample_tasks(pool: list[dict], n: int, seed: int = 42) -> list[dict]:
    """Fixed-seed sample so every setup, run and teammate sees the same tasks."""
    rng = random.Random(seed)
    chosen = rng.sample(pool, k=min(n, len(pool)))
    return sorted(chosen, key=lambda t: t["task_id"])


def save_tasks(tasks: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for t in tasks:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")


def load_tasks(path: Path, limit: int | None = None) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        tasks = [json.loads(line) for line in f if line.strip()]
    return tasks[:limit] if limit else tasks

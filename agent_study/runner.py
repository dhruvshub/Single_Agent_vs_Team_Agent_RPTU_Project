"""Experiment loop with append-only logging and resume.

Each (setup, run, task) result is written to JSONL the moment it finishes, so a
interrupted run (for example a Colab disconnect) can simply be restarted and skips what is already done.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .agents import SETUPS
from .evaluation import run_tests


def load_done_keys(path: Path) -> set[tuple]:
    done = set()
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    done.add((r["setup"], r["run"], r["task_id"]))
    return done


def run_experiment(cfg, backend, tasks: list[dict], verbose: bool = True) -> Path:
    out_path = Path(cfg.results_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = load_done_keys(out_path)
    total = len(cfg.run_seeds) * len(tasks) * len(cfg.setups)
    n = 0
    with open(out_path, "a", encoding="utf-8") as f:
        # run -> task -> setup: partial results stay balanced across setups
        for run_idx, seed in enumerate(cfg.run_seeds):
            for task in tasks:
                task_seed = seed * 10_000 + task["task_id"]  # same seed for all setups (paired)
                for sid in cfg.setups:
                    n += 1
                    if (sid, run_idx, task["task_id"]) in done:
                        continue
                    out = SETUPS[sid].run(task, backend, cfg, task_seed)
                    v = run_tests(out.code, task["test_list"], task.get("test_setup_code", ""),
                                  cfg.test_timeout_s)
                    rec = {
                        "model": backend.name, "prompt_version": cfg.prompt_version, "setup": sid, "run": run_idx, "seed": seed,
                        "task_id": task["task_id"], "passed": v.passed,
                        "error_type": v.error_type, "error_msg": v.error_msg,
                        "n_calls": len(out.calls),
                        "prompt_tokens": out.prompt_tokens,
                        "completion_tokens": out.completion_tokens,
                        "total_tokens": out.total_tokens,
                        "gpu_seconds": round(out.gpu_seconds, 4),
                        "wall_seconds": round(out.wall_seconds, 4),
                        "eval_seconds": round(v.eval_seconds, 4),
                        "plan": out.plan, "plan_had_code": out.plan_had_code, "plan_empty": out.plan_empty,
                        "code": out.code, "raw_final": out.raw_final,
                        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                    }
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    f.flush()
                    if verbose:
                        print(f"[{n}/{total}] {sid} run={run_idx} task={task['task_id']} "
                              f"{'PASS' if v.passed else 'FAIL:' + v.error_type} "
                              f"tok={out.total_tokens}", flush=True)
    return out_path

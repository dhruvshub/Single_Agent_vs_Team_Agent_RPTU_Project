"""Command line interface:  python main.py <command> [options]

  prepare         download MBPP once and sample the 20 study tasks
  download-model  cache a Hugging Face model on the shared file system
  run             run setups x tasks x runs (resumable)
  analyze         tables, stats, plots, disagreement cases
  compare         two result files (e.g. prompt protocol v1 vs v2) side by side
  demo            end-to-end smoke test on synthetic tasks with a fake model (no GPU)
"""
from __future__ import annotations

import argparse
import re
from dataclasses import replace
from pathlib import Path

from .config import ROOT, SETUP_IDS, SUGGESTED_MODELS, RunConfig


def _slug(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model)


def cmd_prepare(a):
    from .data.mbpp import download_mbpp_split, sample_tasks, save_tasks

    pool = download_mbpp_split(a.split)
    if a.exclude:  # fresh sample that shares no task with an earlier one
        from .data.mbpp import load_tasks
        used = {t["task_id"] for t in load_tasks(Path(a.exclude))}
        pool = [t for t in pool if t["task_id"] not in used]
        print(f"excluding {len(used)} tasks from {a.exclude}")
    tasks = sample_tasks(pool, a.n_tasks, a.seed)
    save_tasks(tasks, Path(a.out))
    print(f"Saved {len(tasks)} tasks (seed={a.seed}, pool={len(pool)}) -> {a.out}")
    print("task ids:", [t["task_id"] for t in tasks])


def cmd_download_model(a):
    from huggingface_hub import snapshot_download

    path = snapshot_download(a.model)
    print(f"Model cached at {path}")


def cmd_run(a):
    from .data.mbpp import load_tasks
    from .llm import make_backend
    from .runner import run_experiment

    base = RunConfig()
    cfg = replace(
        base, model=a.model, backend=a.backend, dtype=a.dtype, setups=tuple(a.setups), prompt_version=a.prompts,
        n_tasks=a.n_tasks, run_seeds=tuple(range(a.runs)), temperature=a.temperature,
        tasks_path=Path(a.tasks),
        results_path=Path(a.out) if a.out else ROOT / "results" / (_slug(a.model) + ("" if a.prompts == "v1" else "_" + a.prompts)) / "raw_results.jsonl",
    )
    tasks = load_tasks(cfg.tasks_path, limit=cfg.n_tasks)
    backend = make_backend(cfg, tasks)
    print(f"prompts={cfg.prompt_version} model={cfg.model} setups={cfg.setups} tasks={len(tasks)} runs={len(cfg.run_seeds)} -> {cfg.results_path}")
    run_experiment(cfg, backend, tasks)


def cmd_analyze(a):
    from .analysis import run_analysis

    res = Path(a.results)
    out = Path(a.out) if a.out else res.parent / "analysis"
    r = run_analysis(res, out, Path(a.tasks) if a.tasks else None, a.min_spread)
    print(r["summary"].round(3).to_string(index=False))
    print(f"\nAll outputs in {out}/  (results.md, tables/, figures/, qualitative/)")


def cmd_compare(a):
    from .analysis.compare_versions import write_comparison

    out = Path(a.out) if a.out else Path(a.v2).parent / "compare_v1_v2.md"
    df = write_comparison(Path(a.v1), Path(a.v2), out, a.label1, a.label2)
    print(df.round(3).T.to_string(header=False))
    print(f"\nSaved {out}")


def cmd_demo(a):
    from .analysis import run_analysis
    from .data.demo_tasks import demo_tasks
    from .data.mbpp import save_tasks
    from .llm.mock_backend import MockBackend
    from .runner import run_experiment

    out_dir = ROOT / "results_demo"
    tasks_path = out_dir / "demo_tasks.jsonl"
    results = out_dir / "raw_results.jsonl"
    if results.exists():
        results.unlink()
    tasks = demo_tasks()
    save_tasks(tasks, tasks_path)
    cfg = RunConfig(backend="mock", n_tasks=len(tasks), results_path=results, tasks_path=tasks_path)
    run_experiment(cfg, MockBackend(tasks), tasks, verbose=False)
    r = run_analysis(results, out_dir / "analysis", tasks_path, min_spread=0.34)
    print("DEMO (synthetic tasks + fake model: the numbers mean nothing)\n")
    print(r["summary"].round(3).to_string(index=False))
    print(f"\nOutputs in {out_dir / 'analysis'}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("prepare"); s.set_defaults(fn=cmd_prepare)
    s.add_argument("--n-tasks", type=int, default=20)
    s.add_argument("--seed", type=int, default=42)
    s.add_argument("--split", default="test")
    s.add_argument("--out", default=str(ROOT / "data" / "tasks.jsonl"))
    s.add_argument("--exclude", default=None, help="task file whose tasks must NOT be drawn (fresh sample)")

    s = sub.add_parser("download-model"); s.set_defaults(fn=cmd_download_model)
    s.add_argument("--model", default=SUGGESTED_MODELS[0])

    s = sub.add_parser("run"); s.set_defaults(fn=cmd_run)
    s.add_argument("--model", default=SUGGESTED_MODELS[0], help="; ".join(SUGGESTED_MODELS))
    s.add_argument("--backend", choices=["hf", "mock"], default="hf")
    s.add_argument("--dtype", default="auto")
    s.add_argument("--prompts", choices=["v1", "v2"], default="v2",
                   help="v1 = protocol of the first full run, v2 = revised protocol (default)")
    s.add_argument("--setups", nargs="+", choices=SETUP_IDS, default=list(SETUP_IDS))
    s.add_argument("--n-tasks", type=int, default=20, help="use the first N tasks of the task file")
    s.add_argument("--runs", type=int, default=3)
    s.add_argument("--temperature", type=float, default=0.3)
    s.add_argument("--tasks", default=str(ROOT / "data" / "tasks.jsonl"))
    s.add_argument("--out", default=None)

    s = sub.add_parser("analyze"); s.set_defaults(fn=cmd_analyze)
    s.add_argument("--results", required=True)
    s.add_argument("--tasks", default=str(ROOT / "data" / "tasks.jsonl"))
    s.add_argument("--out", default=None)
    s.add_argument("--min-spread", type=float, default=0.5)

    s = sub.add_parser("compare"); s.set_defaults(fn=cmd_compare)
    s.add_argument("--v1", required=True, help="raw_results.jsonl of the first protocol")
    s.add_argument("--v2", required=True, help="raw_results.jsonl of the second protocol")
    s.add_argument("--label1", default="v1")
    s.add_argument("--label2", default="v2")
    s.add_argument("--out", default=None)

    s = sub.add_parser("demo"); s.set_defaults(fn=cmd_demo)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.fn(args)

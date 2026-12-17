"""Central configuration. Every experiment knob lives here."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETUP_IDS = ("A", "B", "C")
SETUP_NAMES = {
    "A": "A: single agent",
    "B": "B: plan, then code",
    "C": "C: planner + coder",
}

# Models suggested on the kickoff slide. Pick ONE and use it for all setups.
SUGGESTED_MODELS = (
    "Qwen/Qwen2.5-Coder-1.5B-Instruct",
    "Qwen/Qwen3-0.6B",
    "meta-llama/Llama-3.2-1B-Instruct",
    "google/gemma-3-1b-it",
)


@dataclass
class RunConfig:
    model: str = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
    backend: str = "hf"                   # "hf" or "mock"
    dtype: str = "auto"                   # auto | float16 | float32 | bfloat16
    prompt_version: str = "v2"            # "v1" = first full run, "v2" = revised protocol (see README)
    setups: tuple = SETUP_IDS
    n_tasks: int = 20
    run_seeds: tuple = (0, 1, 2)          # 3 runs per task -> variance
    temperature: float = 0.3              # >0 so that repeated runs can differ
    top_p: float = 0.95
    max_new_tokens_plan: int = 384
    max_new_tokens_code: int = 768
    test_timeout_s: float = 10.0
    tasks_path: Path = ROOT / "data" / "tasks.jsonl"
    results_path: Path = ROOT / "results" / "raw_results.jsonl"

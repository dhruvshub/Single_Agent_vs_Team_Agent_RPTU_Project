"""Deterministic fake model for pipeline tests and the offline demo.

It "solves" a task by returning the reference code, corrupted with some
probability. Results produced with it are SYNTHETIC and say nothing about real
models.
"""
from __future__ import annotations

import random
import zlib

from .base import Generation, LLMBackend

PLAN_MARKER = "1. Read the input."


def _n_tokens(s: str) -> int:
    return max(1, len(s.split()))


class MockBackend(LLMBackend):
    name = "mock"

    def __init__(self, tasks: list[dict], base_skill: float = 0.55, plan_bonus: float = 0.12,
                 plan_leaks_code: bool = False):
        self.refs = {t["text"]: t["code"] for t in tasks}
        self.base_skill = base_skill
        self.plan_bonus = plan_bonus
        self.plan_leaks_code = plan_leaks_code  # emulate planners that ignore "no code"

    def generate(self, messages, *, max_new_tokens, temperature, top_p, seed, stop=None) -> Generation:
        blob = "\n".join(m["content"] for m in messages)
        prompt_tokens = _n_tokens(blob)
        task_text = next((t for t in self.refs if t in blob), None)
        wants_code = "```python" in messages[-1]["content"]
        if not wants_code:  # plan request
            text = f"{PLAN_MARKER}\n2. Handle edge cases.\n3. Implement the core logic.\n4. Return the result."
            if self.plan_leaks_code:
                text += "\n```python\ndef leaked():\n    pass\n```\n"
                if stop:  # a real backend stops right after the first stop string
                    cut = min((text.index(x) + len(x) for x in stop if x in text), default=len(text))
                    text = text[:cut]
        elif task_text is None:
            text = "```python\npass\n```"
        else:
            has_plan = PLAN_MARKER in blob
            difficulty = (zlib.crc32(task_text.encode()) % 100) / 100  # fixed per task
            p = self.base_skill + (self.plan_bonus if has_plan else 0.0) + 0.2 - 0.5 * difficulty
            rng = random.Random(zlib.crc32(blob.encode()) + seed)
            code = self.refs[task_text]
            if rng.random() > p:
                code = code.replace("return ", "return None and ", 1) if "return " in code else "def broken(:"
            text = f"```python\n{code}\n```"
        return Generation(text, prompt_tokens, _n_tokens(text), 0.0, 0.0005)

"""Pull the Python code out of a model reply."""
from __future__ import annotations

import re

# Closed fences first; an unterminated final fence (truncated output) is also accepted.
_FENCE = re.compile(r"```[ \t]*(?:python|py|Python)?[ \t]*\n(.*?)(?:```|\Z)", re.DOTALL)


def extract_code(text: str) -> str:
    blocks = [b.strip("\n") for b in _FENCE.findall(text or "")]
    blocks = [b for b in blocks if b.strip()]
    if blocks:
        with_def = [b for b in blocks if re.search(r"^\s*(def|class)\s", b, re.M)]
        return (with_def or blocks)[-1]
    return (text or "").strip()  # no fence at all: try the raw text

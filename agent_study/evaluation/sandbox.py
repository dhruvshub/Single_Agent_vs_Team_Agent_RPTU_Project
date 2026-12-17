"""Run generated code against MBPP's own tests in a separate process.

Every call runs `python -I` in a fresh temp dir with a timeout and (on Linux)
CPU/memory limits. This guards against infinite loops and runaway memory, not
against a determined attacker: only run it on code from the small models of this
study, never on untrusted input.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass


@dataclass
class Verdict:
    passed: bool
    error_type: str      # ok | no_code | syntax_error | wrong_answer | name_error | runtime_error | timeout
    error_msg: str
    eval_seconds: float


def _limits():  # pragma: no cover - runs in the child process
    import resource

    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))


def _classify(stderr: str) -> tuple[str, str]:
    lines = [l for l in stderr.strip().splitlines() if l.strip()]
    last = lines[-1] if lines else ""
    name = last.split(":")[0].strip()
    if name in ("SyntaxError", "IndentationError", "TabError"):
        return "syntax_error", last
    if name == "AssertionError":
        return "wrong_answer", last
    if name == "NameError":  # usually: the function is not defined under the name the tests call
        return "name_error", last
    return "runtime_error", last


def run_tests(code: str, tests: list[str], setup_code: str = "", timeout_s: float = 10.0) -> Verdict:
    t0 = time.perf_counter()
    if not code or not code.strip():
        return Verdict(False, "no_code", "empty code", 0.0)
    program = "\n".join([setup_code or "", code, "", *tests, ""])
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "candidate.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(program)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", path], cwd=tmp, capture_output=True, text=True,
                timeout=timeout_s, env={"PATH": os.environ.get("PATH", "")},
                preexec_fn=_limits if os.name == "posix" else None,
            )
        except subprocess.TimeoutExpired:
            return Verdict(False, "timeout", f"exceeded {timeout_s}s", time.perf_counter() - t0)
    if proc.returncode == 0:
        return Verdict(True, "ok", "", time.perf_counter() - t0)
    kind, msg = _classify(proc.stderr)
    return Verdict(False, kind, msg[:300], time.perf_counter() - t0)

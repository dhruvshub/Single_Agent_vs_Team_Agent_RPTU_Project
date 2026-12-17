"""All prompt text in one place, in two versions.

v1  the protocol of the first full run (kept byte-identical so those results stay reproducible).
v2  revised protocol, motivated by the error analysis of the v1 results (see README, "Protocol v2").

Both versions use the same structure:
  A  single agent          task -> code
  B  plan, then code       ONE agent, same conversation
  C  planner + coder       two roles, separate contexts

NOTE for the mock/test backend: plan prompts must not contain a code fence; code prompts must.
"""
from __future__ import annotations

import ast
import builtins
import re

_BUILTINS = set(dir(builtins))


def required_function_name(task: dict) -> str | None:
    """Function name the MBPP tests call, found by parsing the first assert.

    Skips builtins such as set/sorted/len, so `assert set(f(x)) == {...}` yields `f`.
    Returns None if it cannot be determined (then the prompt just omits the line).
    """
    try:
        tree = ast.parse(task["test_list"][0].strip())
    except (SyntaxError, IndexError, KeyError):
        return None
    for node in ast.walk(tree):  # breadth-first: outermost call first
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id not in _BUILTINS:
            return node.func.id
    return None


# ----------------------------------------------------------------------------- v1 (frozen)
class PromptsV1:
    version = "v1"
    plan_stop = None  # no stop sequence

    SOLO_SYSTEM = (
        "You are an expert Python programmer. "
        "Reply with exactly one Python code block (```python ... ```) containing a "
        "complete, correct solution. Do not add text outside the code block."
    )
    PLANNER_SYSTEM = (
        "You are a software planner. You never write code. Given a programming task, "
        "write a short numbered plan (at most 6 steps) covering the function's inputs "
        "and outputs, edge cases and the algorithm."
    )
    CODER_SYSTEM = (
        "You are an expert Python programmer on a team. A teammate gives you a task and "
        "a plan. Implement it. Reply with exactly one Python code block "
        "(```python ... ```) containing a complete, correct solution. "
        "Do not add text outside the code block."
    )
    CODE_REQUEST = "Write the complete solution as one ```python code block."
    PLAN_REQUEST = "Write a short numbered plan (max 6 steps) for solving this task. Do not write any code."

    solo_system = SOLO_SYSTEM
    planner_system = PLANNER_SYSTEM
    coder_system = CODER_SYSTEM

    def task_prompt(self, task: dict) -> str:
        return f"Task: {task['text']}\nYour code must satisfy this test:\n{task['test_list'][0]}"

    def a_user(self, task):
        return f"{self.task_prompt(task)}\n\n{self.CODE_REQUEST}"

    def b_plan_user(self, task):
        return f"{self.task_prompt(task)}\n\n{self.PLAN_REQUEST}"

    def b_code_user(self):
        return f"Now follow your plan. {self.CODE_REQUEST}"

    def c_plan_user(self, task):
        return f"{self.task_prompt(task)}\n\n{self.PLAN_REQUEST}"

    def c_code_user(self, task, plan):
        return f"{self.task_prompt(task)}\n\nPlan from your teammate:\n{plan.strip()}\n\n{self.CODE_REQUEST}"

    def clean_plan(self, raw: str):
        """v1 hands the raw plan on unchanged. Returns (plan, had_code, is_empty)."""
        return raw, "```" in raw, not raw.strip()


# ----------------------------------------------------------------------------- v2
class PromptsV2:
    """Changes against v1, each motivated by the v1 error analysis:

    1. exact function name in the prompt           (12/180 v1 runs failed with NameError after the
                                                    planner/agent changed the case of the name)
    2. all test examples shown, not only the first (v1 task 55: planner misread the argument order)
    3. plans must be plain text: code is cut off    (v1: 88% of B and 48% of C plans contained code
       at the first code fence and removed          although told not to, which blurred plan vs. code)
    4. tests are ground truth when the plan         (v1 task 55: coder followed a wrong plan)
       disagrees
    """
    version = "v2"
    plan_stop = ["```"]  # stop generating the plan as soon as it starts a code block

    solo_system = PromptsV1.SOLO_SYSTEM
    planner_system = (
        "You are a software planner. You never write code: no code blocks, no snippets, no function "
        "signatures. Given a programming task, write a short numbered plan (at most 6 steps) in plain "
        "English sentences covering inputs and outputs, edge cases and the algorithm. Always use the exact "
        "function name given in the task, and the argument order shown in the test examples."
    )
    coder_system = (
        "You are an expert Python programmer on a team. A teammate gives you a task and a plan. Implement it. "
        "The plan may contain mistakes: the test examples are the ground truth, so if they disagree with the "
        "plan, follow the tests. Use the exact function name given in the task. "
        "Reply with exactly one Python code block (```python ... ```) containing a complete, correct "
        "solution. Do not add text outside the code block."
    )
    CODE_REQUEST = PromptsV1.CODE_REQUEST
    PLAN_REQUEST = (
        "Write a short numbered plan (max 6 steps) in plain English sentences. "
        "Do not write code, code blocks or function signatures. Use the exact required function name."
    )
    EMPTY_PLAN = "(No plan was produced. Solve the task directly from the task description and the tests.)"

    def task_prompt(self, task: dict) -> str:
        name = required_function_name(task)
        lines = [f"Task: {task['text']}"]
        if name:
            lines.append(f"Required function name (exact spelling and case): {name}")
        lines.append("Test examples (your function must pass all of them):")
        lines += [t.strip() for t in task["test_list"]]
        return "\n".join(lines)

    def a_user(self, task):
        return f"{self.task_prompt(task)}\n\n{self.CODE_REQUEST}"

    def b_plan_user(self, task):
        return f"{self.task_prompt(task)}\n\n{self.PLAN_REQUEST}"

    def b_code_user(self):
        return ("Now follow your plan. If the plan disagrees with the test examples, trust the test examples. "
                f"{self.CODE_REQUEST}")

    def c_plan_user(self, task):
        return f"{self.task_prompt(task)}\n\n{self.PLAN_REQUEST}"

    def c_code_user(self, task, plan):
        return (f"{self.task_prompt(task)}\n\nPlan from your teammate:\n{plan.strip()}\n\n"
                f"The plan may contain mistakes; the test examples are the ground truth. {self.CODE_REQUEST}")

    def clean_plan(self, raw: str):
        """Cut the plan at the first code fence. Returns (plan, had_code, is_empty)."""
        had_code = "```" in raw
        plan = raw.split("```")[0].strip()
        if not plan:
            return self.EMPTY_PLAN, had_code, True
        return plan, had_code, False


PROMPTS = {"v1": PromptsV1(), "v2": PromptsV2()}


def get_prompts(version: str):
    try:
        return PROMPTS[version]
    except KeyError:
        raise ValueError(f"unknown prompt version {version!r}; choose from {sorted(PROMPTS)}") from None

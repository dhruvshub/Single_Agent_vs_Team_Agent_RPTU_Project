"""The three experimental conditions.

A  single agent          task -> code
B  plan, then code       ONE agent, same conversation: plan -> code   (the control)
C  planner + coder       TWO roles, separate system prompts and contexts

If C > A but C ~ B, the gain comes from planning, not from having a team.
The prompt text (and plan cleaning) comes from agents/prompts.py, selected by cfg.prompt_version.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ..evaluation.code_extract import extract_code
from ..llm.base import LLMBackend
from .prompts import get_prompts


@dataclass
class CallRecord:
    role: str
    prompt_tokens: int
    completion_tokens: int
    gpu_seconds: float
    wall_seconds: float


@dataclass
class SetupOutput:
    setup: str
    code: str
    raw_final: str
    plan: str = ""
    plan_had_code: bool = False   # did the planner start writing code? (it is cut off in v2)
    plan_empty: bool = False      # nothing usable left after cutting
    calls: list[CallRecord] = field(default_factory=list)

    @property
    def prompt_tokens(self) -> int:
        return sum(c.prompt_tokens for c in self.calls)

    @property
    def completion_tokens(self) -> int:
        return sum(c.completion_tokens for c in self.calls)

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    @property
    def gpu_seconds(self) -> float:
        return sum(c.gpu_seconds for c in self.calls)

    @property
    def wall_seconds(self) -> float:
        return sum(c.wall_seconds for c in self.calls)


class Setup:
    id = "?"

    def run(self, task: dict, backend: LLMBackend, cfg, seed: int) -> SetupOutput:  # pragma: no cover
        raise NotImplementedError

    @staticmethod
    def _call(backend, cfg, out: SetupOutput, role: str, messages, max_new_tokens: int, seed: int,
              stop=None) -> str:
        g = backend.generate(messages, max_new_tokens=max_new_tokens, temperature=cfg.temperature,
                             top_p=cfg.top_p, seed=seed, stop=stop)
        out.calls.append(CallRecord(role, g.prompt_tokens, g.completion_tokens, g.gpu_seconds, g.wall_seconds))
        return g.text


class SingleAgent(Setup):
    id = "A"

    def run(self, task, backend, cfg, seed):
        P = get_prompts(cfg.prompt_version)
        out = SetupOutput("A", "", "")
        msgs = [{"role": "system", "content": P.solo_system},
                {"role": "user", "content": P.a_user(task)}]
        out.raw_final = self._call(backend, cfg, out, "agent", msgs, cfg.max_new_tokens_code, seed)
        out.code = extract_code(out.raw_final)
        return out


class PlanThenCode(Setup):
    id = "B"

    def run(self, task, backend, cfg, seed):
        P = get_prompts(cfg.prompt_version)
        out = SetupOutput("B", "", "")
        msgs = [{"role": "system", "content": P.solo_system},
                {"role": "user", "content": P.b_plan_user(task)}]
        raw_plan = self._call(backend, cfg, out, "agent-plan", msgs, cfg.max_new_tokens_plan, seed,
                              stop=P.plan_stop)
        out.plan, out.plan_had_code, out.plan_empty = P.clean_plan(raw_plan)
        # the cleaned plan is what the agent "said" in the conversation
        msgs += [{"role": "assistant", "content": out.plan},
                 {"role": "user", "content": P.b_code_user()}]
        out.raw_final = self._call(backend, cfg, out, "agent-code", msgs,
                                   cfg.max_new_tokens_code, seed + 1_000_003)
        out.code = extract_code(out.raw_final)
        return out


class PlannerCoder(Setup):
    id = "C"

    def run(self, task, backend, cfg, seed):
        P = get_prompts(cfg.prompt_version)
        out = SetupOutput("C", "", "")
        planner = [{"role": "system", "content": P.planner_system},
                   {"role": "user", "content": P.c_plan_user(task)}]
        raw_plan = self._call(backend, cfg, out, "planner", planner, cfg.max_new_tokens_plan, seed,
                              stop=P.plan_stop)
        out.plan, out.plan_had_code, out.plan_empty = P.clean_plan(raw_plan)
        # The coder only sees the task and the plan, never the planner's own context.
        coder = [{"role": "system", "content": P.coder_system},
                 {"role": "user", "content": P.c_code_user(task, out.plan)}]
        out.raw_final = self._call(backend, cfg, out, "coder", coder,
                                   cfg.max_new_tokens_code, seed + 1_000_003)
        out.code = extract_code(out.raw_final)
        return out


SETUPS: dict[str, Setup] = {"A": SingleAgent(), "B": PlanThenCode(), "C": PlannerCoder()}

"""Offline tests: no GPU, no internet. Run with `python -m pytest -q`."""
import json
from dataclasses import replace

from agent_study.agents import SETUPS
from agent_study.analysis import run_analysis
from agent_study.config import RunConfig
from agent_study.data.demo_tasks import demo_tasks
from agent_study.evaluation import extract_code, run_tests
from agent_study.llm.mock_backend import MockBackend
from agent_study.runner import load_done_keys, run_experiment


def test_extract_code_variants():
    assert extract_code("x\n```python\ndef f():\n    return 1\n```\nbye") == "def f():\n    return 1"
    assert "def g" in extract_code("```python\ndef g():\n    return 2")          # truncated fence
    assert extract_code("def h(): return 3") == "def h(): return 3"            # no fence
    assert "def real" in extract_code("```python\nprint(1)\n```\n```python\ndef real():\n    pass\n```")


def test_sandbox_verdicts():
    t = ["assert f(2)==4"]
    assert run_tests("def f(x):\n    return x*2", t).passed
    assert run_tests("def f(x):\n    return x+1", t).error_type == "wrong_answer"
    assert run_tests("def f(x:\n", t).error_type == "syntax_error"
    assert run_tests("def f(x):\n    return 1/0", t).error_type == "runtime_error"
    assert run_tests("def g(x):\n    return x*2", t).error_type == "name_error"  # f not defined
    assert run_tests("def f(x):\n    while True: pass", t, timeout_s=1).error_type == "timeout"
    assert run_tests("", t).error_type == "no_code"


def test_setups_call_structure():
    tasks = demo_tasks()
    be = MockBackend(tasks)
    cfg = RunConfig(backend="mock")
    calls = {s: len(SETUPS[s].run(tasks[0], be, cfg, 1).calls) for s in "ABC"}
    assert calls == {"A": 1, "B": 2, "C": 2}


def test_runner_resume_and_analysis(tmp_path):
    tasks = demo_tasks()
    cfg = replace(RunConfig(backend="mock"), results_path=tmp_path / "r.jsonl", n_tasks=len(tasks))
    run_experiment(cfg, MockBackend(tasks), tasks, verbose=False)
    n = sum(1 for _ in open(cfg.results_path))
    assert n == 3 * 3 * len(tasks)
    run_experiment(cfg, MockBackend(tasks), tasks, verbose=False)               # resume = no-op
    assert sum(1 for _ in open(cfg.results_path)) == n
    assert len(load_done_keys(cfg.results_path)) == n
    r = run_analysis(cfg.results_path, tmp_path / "out", None, 0.34)
    assert set(r["summary"]["setup"].astype(str)) == {"A", "B", "C"}
    assert (tmp_path / "out" / "figures" / "pass_rate.png").exists()
    assert (tmp_path / "out" / "results.md").exists()


# ------------------------------------------------------------------ prompt protocol v1 / v2
from agent_study.agents.prompts import get_prompts, required_function_name


def test_required_function_name():
    f = lambda t: required_function_name({"test_list": [t]})
    assert f('assert remove_Occ("hello","l") == "heo"') == "remove_Occ"
    assert f("assert set(similar_elements((3, 4),(4, 5))) == set((4,))") == "similar_elements"
    assert f("assert not is_woodall(383)") == "is_woodall"
    assert f("assert math.isclose(area(1), 3.14, rel_tol=0.001)") == "area"
    assert f("assert sorted(foo_bar([3,1,2])) == [1,2,3]") == "foo_bar"
    assert f("assert foo(") is None


def test_v1_prompt_is_unchanged():
    t = demo_tasks()[0]
    assert get_prompts("v1").a_user(t) == (
        "Task: Write a function to sum all numbers in a list.\n"
        "Your code must satisfy this test:\nassert list_sum([1,2,3])==6\n\n"
        "Write the complete solution as one ```python code block.")
    assert get_prompts("v1").plan_stop is None


def test_v2_prompt_has_name_and_all_tests():
    t = demo_tasks()[0]
    u = get_prompts("v2").a_user(t)
    assert "Required function name (exact spelling and case): list_sum" in u
    assert all(x in u for x in t["test_list"])


class _Spy(MockBackend):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.calls = []

    def generate(self, messages, **kw):
        self.calls.append((messages, kw.get("stop")))
        return super().generate(messages, **kw)


def test_v2_plan_is_cut_at_code_fence_and_stop_is_only_for_plans():
    tasks = demo_tasks()
    for sid, n_plan_msgs in (("B", 2), ("C", 1)):
        be = _Spy(tasks, plan_leaks_code=True)
        out = SETUPS[sid].run(tasks[0], be, RunConfig(backend="mock", prompt_version="v2"), 1)
        assert out.plan_had_code and not out.plan_empty
        assert "```" not in out.plan and "leaked" not in out.plan
        assert be.calls[0][1] == ["```"] and be.calls[1][1] is None        # stop only on the plan call
        coder_msgs = be.calls[1][0]
        assert "leaked" not in "\n".join(m["content"] for m in coder_msgs)  # code never reaches the coder
    # v1 hands the raw plan on and flags it
    out1 = SETUPS["C"].run(tasks[0], _Spy(tasks, plan_leaks_code=True), RunConfig(backend="mock", prompt_version="v1"), 1)
    assert out1.plan_had_code and "leaked" in out1.plan


def test_v2_empty_plan_is_handled():
    P = get_prompts("v2")
    plan, had_code, empty = P.clean_plan("```python\ndef f(): pass\n```")
    assert had_code and empty and "No plan was produced" in plan


def test_compare_versions(tmp_path):
    from agent_study.analysis.compare_versions import write_comparison
    tasks = demo_tasks()
    paths = {}
    for v in ("v1", "v2"):
        cfg = replace(RunConfig(backend="mock", prompt_version=v), results_path=tmp_path / f"{v}.jsonl", n_tasks=len(tasks))
        run_experiment(cfg, MockBackend(tasks, plan_leaks_code=True), tasks, verbose=False)
        paths[v] = cfg.results_path
    df = write_comparison(paths["v1"], paths["v2"], tmp_path / "cmp.md")
    assert set(df["setup"]) == {"A", "B", "C"} and "diff" in df.columns
    assert df.loc[df.setup == "C", "plan_had_code_v1"].iloc[0] == 1.0   # v1 leaks are counted from the raw plan
    assert (tmp_path / "cmp.md").exists()

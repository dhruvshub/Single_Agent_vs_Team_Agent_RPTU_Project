# Single Agent vs. Agent Team

*Do AI agent teams actually write better code?* A controlled study on MBPP with one small open model
used in three conditions (RPTU ML Group student project, deadline 16.12.2026).

| Setup | What happens | Purpose |
|---|---|---|
| **A** single agent | task -> code (1 call) | baseline |
| **B** plan, then code | ONE agent, same conversation: plan -> code (2 calls) | **control**: just add planning |
| **C** planner + coder | planner (plan only) -> coder (sees task + plan only) (2 calls) | the "team" |

Research questions: **Q1** C vs A (does the team solve more?), **Q2** C vs B (teamwork or just planning?),
**Q3** cost per extra solved task (tokens, GPU time).

## Layout

```
main.py                         entry point (python main.py <command>)
agent_study/
  config.py                     all knobs (model, seeds, temperature, token limits)
  data/mbpp.py                  load / sample / cache MBPP (20 tasks, fixed seed 42)
  data/demo_tasks.py            10 synthetic tasks for the offline demo/tests only
  llm/base.py                   backend interface + Generation (tokens, GPU s, wall s)
  llm/hf_backend.py             transformers backend (fp16, Gemma 3 -> fp32, Qwen3 no-think)
  llm/mock_backend.py           fake model for tests (synthetic!)
  agents/prompts.py             ALL prompts in one file
  agents/setups.py              the three setups A / B / C
  evaluation/code_extract.py    pull code from the reply
  evaluation/sandbox.py         run MBPP tests in a subprocess (timeout, rlimits)
  runner.py                     setups x tasks x runs loop, JSONL log, resume
  analysis/                     metrics, paired stats, plots, disagreement cases,
                                compare_versions.py (v1 vs v2 side by side)
scripts/                        robustness_checks.py (extra statistical checks)
tests/test_pipeline.py          offline tests (python -m pytest -q)
docs/WEEKLY_REPORT.md           week-wise report (Weeks 1-6)
```

## Quickstart

```bash
pip install -r requirements.txt
python -m pytest -q                      # 4 offline tests
python main.py demo                      # full pipeline on synthetic data, no GPU (numbers are meaningless)

python main.py prepare                   # download MBPP, sample 20 tasks -> data/tasks.jsonl
python main.py run --setups A --n-tasks 5 --runs 1       # Week-1 smoke test
python main.py run                       # everything: 3 setups x 20 tasks x 3 runs
python main.py analyze --results results/<model>/raw_results.jsonl
```

Results are appended to `results/<model>/raw_results.jsonl` after every task, so an interrupted job just
resumes. `analyze` writes `results.md`, `tables/*.csv`, `figures/*.png` and `qualitative/disagreements.md`.

### Google Colab (T4)
```python
!git clone <your repo> && cd <repo> && pip install -q -r requirements.txt
!python main.py prepare && python main.py run --n-tasks 5 --runs 1   # then the full run
```

## Protocol v2 (revised prompts) and how to compare it with v1

The first full run (**v1**, one model, 20 tasks x 3 runs) showed no difference between A, B and C, and three
problems in the error analysis. **v2** addresses them. v1 stays available (`--prompts v1`, byte-identical to the
first run) so both can be reported.

| # | Change in v2 (all three setups unless noted) | Evidence in v1 |
|---|---|---|
| 1 | The exact function name is given in the prompt (parsed from the first test) and planner/coder must use it | 12 of 180 runs failed with `NameError` after the name's case was changed; 9 of them in C, none in A |
| 2 | All test examples are shown, not only the first | Task 55: planner read the call `tn_gp(1,5,2)` as (a, r, n) instead of (a, n, r) |
| 3 | Plans must be plain text: generation stops at the first code fence and any code is removed (flag `plan_had_code` is logged) | 88% of B plans and 48% of C plans contained code despite "do not write any code" |
| 4 | B and C: "the test examples are the ground truth; if the plan disagrees, follow the tests" | Task 55: coder followed a wrong plan |

Also new: error type `name_error` (separate from `runtime_error`), columns `name_error_share` and
`plan_had_code_share` in the summary, and `prompt_version` in every record.

```bash
python main.py run --prompts v2                       # default; results/<model>_v2/raw_results.jsonl
python main.py analyze --results results/<model>_v2/raw_results.jsonl
python main.py compare --v1 results/<model>/raw_results.jsonl --v2 results/<model>_v2/raw_results.jsonl
```

**How to report it honestly.** The v2 changes were chosen after looking at v1 errors on the same 20 tasks, so
the v1 -> v2 gain on those tasks is optimistic. For a cleaner test, draw 20 *new* tasks and run both protocols on them:

```bash
python main.py prepare --seed 43 --exclude data/tasks.jsonl --out data/tasks_fresh.jsonl
python main.py run --prompts v1 --tasks data/tasks_fresh.jsonl --out results/fresh_v1/raw_results.jsonl
python main.py run --prompts v2 --tasks data/tasks_fresh.jsonl --out results/fresh_v2/raw_results.jsonl
python main.py compare --v1 results/fresh_v1/raw_results.jsonl --v2 results/fresh_v2/raw_results.jsonl --out results/fresh_compare.md
```
Showing all tests (change 2) is the usual MBPP prompting protocol, but it means absolute v2 pass rates are not
comparable with papers that show only one test. State this in the method section.

## Design decisions (state them in the report)

* **Same model, same decoding everywhere** (temperature 0.3, top-p 0.95); seeds depend on (run, task) and are
  identical across setups, so comparisons are paired. Repeated runs differ because sampling is on.
* **A and B share the system prompt** (v1 and v2); the only difference is the planning turn. C uses separate role prompts
  and separate contexts (the coder never sees the planner's conversation, only the plan).
* **Tokens = prompt + completion tokens over all calls** of a task. **GPU time** = synchronized time inside
  `generate`; **run time** = wall-clock of all model calls (test execution is logged separately as `eval_seconds`).
* **Pass** = all of MBPP's `test_list` asserts succeed. The prompt shows the first test so the function name is known (standard MBPP practice).
* **Statistics** are paired on the task level (per-task pass rate over runs): mean difference, bootstrap 95% CI
  and Wilcoxon signed-rank. With 20 tasks power is low; interpret effect sizes and CIs, and treat a null result as a result.
* The sandbox limits time and memory but is not a security boundary; only run it on this study's outputs.

## Repository map

```
agent_study/   code            scripts/   robustness_checks.py      tests/   offline tests
notebooks/     01 = protocol v1 only (the project plan), 02 = protocol v2 + fresh tasks (extra work)
results/       raw results and analysis of the four runs (see results/README.md)
data/          the two task files and TASK_IDS.md (ids of the 40 tasks, how to recreate them)
docs/          WEEKLY_REPORT.md
```

What the project asked for is the v1 protocol (one model, 3 setups, 20 tasks, 3 runs). Protocol v2 and the fresh-task
run are an extension made after the error analysis of the first run; report them as such.

Data: tasks come from MBPP (Austin et al., 2021), loaded from `google-research-datasets/mbpp` on Hugging Face
(listed there as CC BY 4.0; check before redistributing task files). Add a LICENSE file for your own code.

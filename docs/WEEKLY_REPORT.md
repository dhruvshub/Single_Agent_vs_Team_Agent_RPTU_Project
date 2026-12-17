# Week-wise report: Single Agent vs. Agent Team

**Project:** Do AI agent teams actually write better code? (RPTU ML Group, AI software engineering)
**Kickoff:** 02.11.2026 · **Weekly meeting:** Mondays 12:00 · **Deadline:** 16.12.2026 (report + 5 min talk)
**Design:** one small open model, 3 setups (A single agent, B plan then code, C planner + coder), 20 MBPP tasks, 3 runs each.

How to read this report: each week lists the goal from the kickoff plan, what the repository provides for it,
the exact steps, the done-criteria, and a **Status / findings** block. Blocks marked *(fill in)* hold measured
values and must be completed from your own runs. Nothing in this report is a measured result yet.

| Week | Dates | Phase | Goal | Meeting |
|---|---|---|---|---|
| 1 | 02.11 – 08.11 | Setup | MBPP, test runner, setup A on 5 tasks | Mon 09.11 |
| 2 | 09.11 – 15.11 | Build | Setups B and C, logging | Mon 16.11 |
| 3 | 16.11 – 22.11 | Run | 3 setups × 20 tasks × 3 runs | Mon 23.11 |
| 4 | 23.11 – 29.11 | Analyze | Tables, plots, stats, odd cases | Mon 30.11 |
| 5 | 30.11 – 06.12 | Write | 3–4 page report | Mon 07.12 |
| 6 | 07.12 – 16.12 | Wrap up | Hand in, 5 min talk | Mon 14.12 |

---

## Week 1 — Setup (02.11 – 08.11)

**Goal:** get MBPP, a test runner, and setup A working on 5 tasks. The whole pipeline must run end to end on a few tasks by the end of the week (the schedule front-loads risk).

**Repository support**
- `data/mbpp.py` loads MBPP and draws the 20 study tasks with a fixed seed (42); `prepare` caches them as `data/tasks.jsonl`.
- `evaluation/sandbox.py` runs the generated code against MBPP's own `test_list` in a subprocess with timeout and memory limit; `evaluation/code_extract.py` extracts the code block.
- `llm/hf_backend.py` wraps Hugging Face transformers (fp16 on a Colab T4, fp32 for Gemma 3, Qwen3 thinking off).
- `agents/setups.py::SingleAgent` is setup A.

**Steps**
1. Open the Colab notebook with a T4 GPU runtime and install the requirements (`pip install -r requirements.txt`).
2. `python -m pytest -q` and `python main.py demo` to verify the pipeline without a GPU.
3. `python main.py run --setups A --n-tasks 5 --runs 1`; open `results/<model>/raw_results.jsonl` and read a few raw outputs.
4. Pick **one** model (suggestions: Qwen2.5-Coder-1.5B-Instruct, Qwen3-0.6B, Llama 3.2 1B, Gemma 3 1B) and time one task to size the later job.

**Done when**
- [ ] Environment works on Colab (T4 GPU)
- [ ] Model and the 20 task ids are fixed and written down
- [ ] Setup A runs on 5 tasks, results logged, tests executed automatically
- [ ] Code extraction checked by eye on the 5 outputs (any failures that are extraction problems, not model errors?)

**Status / findings** *(fill in)*: model chosen: ____ · platform: ____ · setup A on 5 tasks: __ / 5 passed · seconds per task: ____ · problems and fixes: ____

**Risks:** Gemma 3 gives empty output in fp16 (handled: fp32); the Colab session can disconnect (finished results are kept within the session).

---

## Week 2 — Build (09.11 – 15.11)

**Goal:** add setups B and C, plus logging.

**Repository support**
- `agents/prompts.py` holds every prompt; `agents/setups.py` has `PlanThenCode` (B) and `PlannerCoder` (C).
  - **B** is the control: the same agent and the same system prompt as A, one extra planning turn in the same conversation.
  - **C** is the team: a planner role that must not write code, and a coder that sees only the task and the plan.
- `runner.py` logs one JSONL record per (setup, run, task): pass/fail, error type, plan, code, prompt/completion/total tokens, GPU seconds, wall seconds, number of calls. Finished items are skipped on restart.

**Steps**
1. Read the plans produced by B and C on 3–5 tasks. Check that C's planner really outputs no code and that the coder uses the plan.
2. `python main.py run --n-tasks 5 --runs 1` (all three setups) and verify the token and time columns look sane (B and C should cost more than A).
3. Freeze the prompts and decoding settings (temperature 0.3, top-p 0.95, token limits in `config.py`) **before** the full run; changing them later invalidates earlier runs.

**Done when**
- [ ] A, B, C all run on 5 tasks
- [ ] Logs contain tokens, GPU time, wall time, plan and code
- [ ] Prompts frozen and the freeze date noted

**Status / findings** *(fill in)*: pass counts on 5 tasks A/B/C: __/__/__ · tokens per task A/B/C: __/__/__ · prompt changes made and why: ____

**Risks:** The comparison is only fair if A and B differ by planning alone: do not tune prompts for one setup only.

---

## Week 3 — Run (16.11 – 22.11)

**Goal:** run everything: 3 setups × 20 tasks × 3 runs = 180 task-runs (about 300 model calls).

**Repository support:** `runner.py` (resume-safe), run order run → task → setup so a partial result is balanced across setups.

**Steps**
1. `python main.py run` in the Colab notebook (T4 GPU runtime).
2. If the runtime is interrupted, run the cell again: completed items are skipped.
3. Check completeness: `analyze` warns if any setup has fewer than 20 × 3 results.
4. Keep `raw_results.jsonl` untouched; all later work reads from it.

**Done when**
- [ ] 180 records in `raw_results.jsonl` (60 per setup)
- [ ] No setup missing tasks; the same model and settings for all records
- [ ] Raw file backed up

**Status / findings** *(fill in)*: total wall time: ____ · restarts needed: ____ · anomalies (timeouts, empty outputs, truncated code): ____

**Risks:** Truncated outputs from `max_new_tokens` (check `error_type`/`raw_final` for cut-off code); a Colab disconnect (keep the tab open; rerun the cell to resume).

---

## Week 4 — Analyze (23.11 – 29.11)

**Goal:** tables, plots, statistics, and a look at the cases where the setups disagree.

**Repository support:** `python main.py analyze --results results/<model>/raw_results.jsonl` produces
- `tables/summary.csv`: pass rate (mean, std over runs), flaky-task share, tokens, GPU and wall seconds per task, tokens per solved task;
- `tables/stats_pass_rate.csv`: paired mean difference, bootstrap 95% CI, Wilcoxon p, tasks better/worse/tied for **C vs A (Q1)**, **C vs B (Q2)** and B vs A;
- `tables/incremental_cost.csv`: extra tokens and GPU seconds per extra solved task (**Q3**), undefined if there is no gain;
- `figures/`: pass rate with run variance, cost vs accuracy, run time, per-task heat map;
- `qualitative/disagreements.md`: tasks with a large pass-rate spread, with plan, code and error per setup.

**Steps**
1. Run `analyze`; check the numbers against a hand count on two tasks.
2. Answer the three questions in one sentence each, with effect size and confidence interval (not only p-values).
3. Read the 5–8 disagreement tasks and write the diagnosis under each: wrong plan, plan ignored by the coder, correct plan but coding slip, or sampling noise?
4. Look at variance: which tasks flip between runs, and does any setup look better only because of luck?

**Done when**
- [ ] Q1, Q2, Q3 each answered from the tables
- [ ] 5–8 odd cases diagnosed in writing
- [ ] Figures readable (labels, units, caption text drafted)

**Status / findings** *(fill in)*

| Setup | Pass rate (mean ± std over runs) | Tokens / task | GPU s / task |
|---|---|---|---|
| A single agent | ____ | ____ | ____ |
| B plan, then code | ____ | ____ | ____ |
| C planner + coder | ____ | ____ | ____ |

Q1 (C vs A): ____ · Q2 (C vs B): ____ · Q3 (cost per extra solved task): ____ · main failure types: ____

**Risks:** Only 20 tasks: a difference of one or two tasks is within noise; say so and rely on intervals. "Teams don't help" is a valid finding.

---

## Week 5 — Write (30.11 – 06.12)

**Goal:** the 3–4 page report.

**Suggested structure**

| Section | Content | Source in the repo |
|---|---|---|
| 1 Introduction (½ p) | Question, why it matters, the three setups | kickoff deck |
| 2 Method (1 p) | Model, MBPP sample (20 tasks, seed 42), prompts, decoding, metrics, statistics | `README.md` design decisions, `config.py`, `prompts.py` |
| 3 Results (1–1½ p) | Summary table, pass-rate figure, cost-vs-accuracy figure, stats table | `results.md`, `figures/` |
| 4 Analysis of odd cases (½–1 p) | 3–4 tasks with diagnosis | `qualitative/disagreements.md` |
| 5 Discussion and limits (½ p) | Answer Q1–Q3, small n, one model, MBPP simplicity, temperature | your notes |

**Steps:** write Method first (it is stable), then Results from the generated tables, then the cases; keep every number traceable to a file in `results/`.

**Done when**
- [ ] Complete draft sent before the Monday 07.12 meeting
- [ ] All figures and tables referenced in the text
- [ ] Code runs from a clean checkout following the README (rerunnable by others)

**Status / findings** *(fill in)*: draft length: __ pages · open points from the supervisor: ____

---

## Week 6 — Wrap up (07.12 – 16.12)

**Goal:** hand in by **16.12.2026**: code for all three setups that others can rerun, results (tables, plots, stats), the 3–4 page report, and a 5 min talk.

**Steps**
1. Incorporate feedback from the 07.12 meeting; final proofread.
2. Final check of the repository: `python -m pytest -q`, `python main.py demo`, README commands, a pinned `requirements.txt`, the raw results file and the analysis folder included.
3. Talk (5 min max): 1 slide question and setups, 1 slide method and metrics, 2 slides results (pass rate with variance, cost vs accuracy), 1 slide one odd case, 1 slide take-away and limits.
4. Hand in on or before 16.12.

**Done when**
- [ ] Code, results, report submitted
- [ ] Talk rehearsed to under 5 minutes

**Status / findings** *(fill in)*: submitted on: ____

---

## Appendix: command cheat sheet

```bash
python -m pytest -q                                              # offline tests
python main.py demo                                              # synthetic smoke test, no GPU
python main.py prepare                                           # MBPP -> data/tasks.jsonl
python main.py run --setups A --n-tasks 5 --runs 1               # Week 1
python main.py run --n-tasks 5 --runs 1                          # Week 2
python main.py run                                               # Week 3
python main.py analyze --results results/<model>/raw_results.jsonl   # Week 4
```

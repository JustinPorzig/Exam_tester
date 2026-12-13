<div align="center">

# 🐍 Python Basic Exam Simulator

### 42-exam-style Python exam — 6 levels · 14 subjects · always 100 points

![Levels](https://img.shields.io/badge/levels-6-blue?style=flat-square)
![Subjects](https://img.shields.io/badge/subjects-14-orange?style=flat-square)
![Score](https://img.shields.io/badge/total%20score-100-brightgreen?style=flat-square)
![Assignments](https://img.shields.io/badge/assignments-DE%20%2B%20EN-lightgrey?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)

**[↩ Exam Suite](../README.md)** · [C Exam](../c_exam/README.md) · [Python Medium](../python_medium/README.md)

</div>

> Self-contained exam environment for the [42exam.net](https://42exam.net) **Rank 03**
> questionnaire (Python pool, 6 levels). **Part of the [Exam Suite](../README.md)** —
> identical layout and rules as the [C Exam](../c_exam/README.md) and
> [Python Medium](../python_medium/README.md); requires only Python 3 (≥ 3.8, tested
> with 3.14) — no further dependencies.

## 🎯 Quick facts

|  |  |
|---|---|
| **Levels** | 6 — one random question per level, unlocked sequentially |
| **Score** | **always 100** (4 × 17 + 2 × 16), all-or-nothing per question |
| **Timer** | 3 h overall (`EXAM_TIME=<sec>`) + automatic live countdown |
| **Attempts** | unlimited per level — advance only on RICHTIG |
| **Language** | assignments in DE/EN (`EXAM_LANG`, default `de`) |
| **Abort** | `q` any time (with confirmation) |
| **Write folder** | fixed path: `python_basic/WORK` → current level workspace (re-pointed per level) |
| **Result** | `state/result_<stamp>.txt` per finished run |

## 🌐 Subjects (14, as of the site data 2026-12)

| Level | Subjects |
|-------|----------|
| 1 | py_bracket_validator, py_cryptic_sorter |
| 2 | py_echo_validator, py_mirror_matrix |
| 3 | py_hidenp, py_inter, py_number_base_converter, py_pattern_tracker |
| 4 | py_anagram, py_shadow_merge, py_string_permutation_checker |
| 5 | py_string_sculptor, py_twist_sequence |
| 6 | py_whisper_cipher |

## 🚀 Usage

```bash
make verify     # test suite: 14 harnesses against refs/*.py → PASS=14 FAIL=0 SKIP=0
make exam       # start the exam (6 levels, 1 random question per level)
make clean      # empty state/
```

## 🎮 Exam flow

Per level **one random** question is displayed; the candidate writes the code into
the shown workspace (`state/work/...`) and presses **ENTER** to submit — on FALSCH
(wrong) you may retry **unlimited times**, only RICHTIG (correct) advances a level;
**q** quits.

**A new run clears old state:** when starting an exam, the controller automatically
removes `state/work/`, `state/exam.state` and all `state/result_*.txt` — every
attempt starts with an empty workspace.

## 🔧 Environment variables

| Variable | Default | Effect |
|----------|---------|--------|
| `EXAM_LANG` | `de` | assignment language (`de`/`en`) |
| `EXAM_TIME` | `10800` | overall timer in seconds |
| `EXAM_FORCE_LEVEL1..6` | – | force a specific subject directory (only if it exists; otherwise warning + random) — for deterministic end-to-end runs |

## 🧪 Harness contract

Every harness runs as `python3 harness.py <candidate.py>`; exit 0 = all tests passed.
The harnesses check (1) the **official assignment examples** (taken 1:1 from the site
data) and (2) hand-checked edge cases. Comparisons are strict (value **and** type —
`True` ≠ `1`). Functions may be defined with or without the `py_` prefix (both are
accepted).

## ⚠️ Forbidden functions

Individual assignments forbid certain functions (e.g. `sorted()`/`.sort()`). The
harnesses do **not** enforce this (deliberately: scanning the source for banned calls
would be error-prone) — but the reference solutions in `refs/` follow the rules and
serve as a legal example.

## 🧰 Project layout

<details>
<summary>click to expand</summary>

```text
subjects/level<N>/<name>/   assignment_de.txt / assignment_en.txt (the assignment),
                            harness.py (grader), candidate_file (manifest), type
refs/<name>.py              reference solutions (one per subject)
tester/exam.py              exam controller (random choice, timer, grading)
tester/testlib.py           test library used by all harnesses
run_tests.sh                test suite: all harnesses against refs/
start_exam.sh               start the exam (entry point; live timer runs automatically)
Makefile                    verify / exam / clean
state/                      runtime data (workspaces, exam.state, results)
```

</details>

---

**↩ [Back to Exam Suite](../README.md)** · good luck! 🍀
<div align="center">

# 🐍 Python Medium Exam Simulator

### 42-exam-style Python exam — 4 levels · 7 subjects · always 100 points

![Levels](https://img.shields.io/badge/levels-4-blue?style=flat-square)
![Subjects](https://img.shields.io/badge/subjects-7-orange?style=flat-square)
![Score](https://img.shields.io/badge/total%20score-100-brightgreen?style=flat-square)
![Assignments](https://img.shields.io/badge/assignments-DE%20%2B%20EN-lightgrey?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white)

**[↩ Exam Suite](../README.md)** · [C Exam](../c_exam/README.md) · [Python Basic](../python_basic/README.md)

</div>

> Self-contained exam environment for the [42exam.net](https://42exam.net) **Rank 04**
> questionnaire (Python pool, 4 levels). **Part of the [Exam Suite](../README.md)** —
> identical layout and rules as the [C Exam](../c_exam/README.md) and
> [Python Basic](../python_basic/README.md); requires only Python 3 (≥ 3.8, tested
> with 3.14) — no further dependencies.

## 🎯 Quick facts

|  |  |
|---|---|
| **Levels** | 4 — one random question per level, unlocked sequentially |
| **Score** | **always 100** (4 × 25), all-or-nothing per question |
| **Timer** | 3 h overall (`EXAM_TIME=<sec>`) + automatic live countdown |
| **Attempts** | unlimited per level — advance only on RICHTIG |
| **Language** | assignments in DE/EN (`EXAM_LANG`, default `de`) |
| **Abort** | `q` any time (with confirmation) |
| **Write folder** | fixed path: `python_medium/WORK` → current level workspace (re-pointed per level) |
| **Result** | `state/result_<stamp>.txt` per finished run |

## 🌐 Subjects (7, as of the site data 2026-12)

| Level | Subjects |
|-------|----------|
| 1 | py_array_rotation_detector, py_constellation_mapper |
| 2 | py_list_intersection_finder, py_merge_sorted_lists |
| 3 | py_palindrome_partitioner, py_package_dependency_resolver |
| 4 | py_sliding_window_maximum |

## 🚀 Usage

```bash
make verify     # test suite: 7 harnesses against refs/*.py → PASS=7 FAIL=0 SKIP=0
make exam       # start the exam (4 levels, 1 random question per level)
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
| `EXAM_FORCE_LEVEL1..4` | – | force a specific subject directory (only if it exists; otherwise warning + random) — for deterministic end-to-end runs |

## 🧪 Harness contract

Every harness runs as `python3 harness.py <candidate.py>`; exit 0 = all tests passed.
The harnesses check (1) the **official assignment examples** (taken 1:1 from the site
data) and (2) hand-checked edge cases. Comparisons are strict (value **and** type —
`True` ≠ `1`). Functions may be defined with or without the `py_` prefix (both are
accepted).

## ⚠️ Forbidden functions

Three assignments forbid certain functions: `collections.deque.rotate()`
(py_array_rotation_detector), `sorted()`/`.sort()`/`heapq.merge()`
(py_merge_sorted_lists) and `graphlib.TopologicalSorter`
(py_package_dependency_resolver). The harnesses do **not** enforce this (deliberately:
scanning the source for banned calls would be error-prone) — but the reference
solutions in `refs/` follow the rules and serve as a legal example.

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
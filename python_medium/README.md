# Python Medium Exam Simulator (42exam.net)

Self-contained exam environment for the 42exam.net **Rank 04** questionnaire
(Python pool, 4 levels). Identical layout to the C exam (`../c_exam`) and
the Python Basic exam (`../python_basic`); requires only Python 3
(≥ 3.8, tested with 3.14) — no further dependencies.

## Layout

```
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

## Subjects (7, as of the site data 2026-12)

| Level | Subjects |
|-------|----------|
| 1 | py_array_rotation_detector, py_constellation_mapper |
| 2 | py_list_intersection_finder, py_merge_sorted_lists |
| 3 | py_palindrome_partitioner, py_package_dependency_resolver |
| 4 | py_sliding_window_maximum |

## Usage

```bash
make verify     # test suite: 7 harnesses against refs/*.py → PASS=7 FAIL=0 SKIP=0
make exam       # start the exam (4 levels, 1 random question per level)
make clean      # empty state/
```

Flow: per level **one random** question is displayed; the candidate writes the code
into the shown workspace (`state/work/...`) and presses **ENTER** to submit it — on
FALSCH (wrong) you may retry **unlimited times**, only RICHTIG (correct) advances a
level; **q** quits. The total score is **always 100 points — no matter how many
levels** you pass (here: 4 levels à 25 points), all-or-nothing, with an overall
timer across all levels (sum 100 points — like the original exam).

**A new run clears old state:** when starting an exam, the controller automatically
removes `state/work/`, `state/exam.state` and all `state/result_*.txt` — every
attempt starts with an empty workspace.

## Environment variables

| Variable | Default | Effect |
|----------|---------|--------|
| `EXAM_LANG` | `de` | assignment language (`de`/`en`) |
| `EXAM_TIME` | `10800` | overall timer in seconds |
| `EXAM_FORCE_LEVEL1..4` | – | force a specific subject directory (only if it exists; otherwise warning + random) — for deterministic end-to-end runs |

## Harness contract

Every harness runs as `python3 harness.py <candidate.py>`; exit 0 = all tests
passed. The harnesses check (1) the **official assignment examples** (taken 1:1
from the site data) and (2) hand-checked edge cases. Comparisons are strict (value
**and** type — `True` ≠ `1`). Functions may be defined with or without the `py_`
prefix (both are accepted).

## Note on forbidden functions

Three assignments forbid certain functions: `collections.deque.rotate()`
(py_array_rotation_detector), `sorted()`/`.sort()`/`heapq.merge()`
(py_merge_sorted_lists) and `graphlib.TopologicalSorter`
(py_package_dependency_resolver). The harnesses do **not** enforce this
(deliberately: scanning the source for banned calls would be error-prone) — but
the reference solutions in `refs/` follow the rules and serve as a legal example.
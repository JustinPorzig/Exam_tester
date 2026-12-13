<div align="center">

# ⚙️ C Exam Simulator

### 42-exam-style C exam — 4 levels · 41 subjects · always 100 points

![Levels](https://img.shields.io/badge/levels-4-blue?style=flat-square)
![Subjects](https://img.shields.io/badge/subjects-41-orange?style=flat-square)
![Score](https://img.shields.io/badge/total%20score-100-brightgreen?style=flat-square)
![Assignments](https://img.shields.io/badge/assignments-DE%20%2B%20EN-lightgrey?style=flat-square)
![Toolchain](https://img.shields.io/badge/toolchain-gcc%20%2B%20make-00599C?style=flat-square)

**[↩ Exam Suite](../README.md)** · [Python Basic](../python_basic/README.md) · [Python Medium](../python_medium/README.md)

</div>

> Self-contained exam environment for the **C pool** (41 subjects incl. `ft_putstr`),
> modeled after the [42exam.net](https://42exam.net) Rank 02 exam. **Part of the
> [Exam Suite](../README.md)** — identical rules as the Python exams; copy this folder
> anywhere and it works standalone.

## 🎯 Quick facts

|  |  |
|---|---|
| **Levels** | 4 — one random question per level, unlocked sequentially |
| **Score** | **always 100** (4 × 25), all-or-nothing per question |
| **Timer** | 3 h overall (`EXAM_TIME=<sec>`) + automatic live countdown |
| **Attempts** | unlimited per level — advance only on RICHTIG |
| **Language** | assignments in DE/EN (`EXAM_LANG`, default `de`) |
| **Abort** | `q` any time (with confirmation) |
| **Write folder** | fixed path: `c_exam/WORK` → current level workspace (re-pointed per level) |
| **Result** | `state/result_<stamp>.txt` per finished run |

<details>
<summary>🗑️ Removed from the original Rank 02 pool</summary>

`print_bits`, `reverse_bits`, `swap_bits`, `is_power_of_2`, `max`, `ft_atoi_base`,
`hidenp`, `lcm`, `paramsum`, `pgcd`, `print_hex`, `tab_mult`, `fprime`, `options`,
`rev_wstr` — these are **not** part of this exam.

</details>

## 🚀 Usage

```sh
make verify   # = ./run_tests.sh  →  PASS=41 FAIL=0 SKIP=0
make exam     # = ./start_exam.sh → start the exam (live timer runs automatically)
make clean    # remove state/work + results
```

## 🎮 Exam flow

Per level one question is chosen at random, the assignment is displayed, the
candidate writes code in `state/work/levelN/<subject>/`, and pressing **ENTER**
grades it. **Unlimited attempts per level** — only RICHTIG (correct) advances to the
next level; `q` quits. After 4 passed levels (or time-out / SIGALRM / abort)
`state/result_<stamp>.txt` is written.

**A new run clears old attempts** — when starting an exam (`make exam` /
`start_exam.sh` / `tester/exam` directly), the controller automatically removes the
previous state: `state/work/`, `state/exam.state` and all `state/result_*.txt`. Every
run therefore starts with an empty workspace — old candidate files from a previous
attempt cannot be graded unintentionally.

## 🔧 Environment variables

| Variable | Default | Effect |
|---|---|---|
| `EXAM_LANG` | `de` | assignment language (`de`/`en`) |
| `EXAM_TIME` | `10800` | overall timer in seconds (3 h) |
| `EXAM_CFLAGS` | `-Wall -Wextra -Werror` | extra compiler flags for harness **and** candidate |
| `EXAM_FORCE_LEVEL1..4` | – | force a specific subject (only if it exists; otherwise warning + random) |

## 🛠️ Compiler flags

`run_tests.sh` compiles with `gcc -Wall -Wextra -Werror -O2`; the exam controller
uses `EXAM_CFLAGS` (default `-Wall -Wextra -Werror`, see `tester/exam.c`) for
harness **and** candidate code. `start_exam.sh` and `tester/Makefile` build the
controller code itself with `-Wall -Wextra -Werror -O2`.

## 🧰 Project layout

<details>
<summary>click to expand</summary>

- `subjects/level1..4/<name>/` — per subject: `assignment_de.txt` /
  `assignment_en.txt` (the assignment, language chosen via `EXAM_LANG`),
  `harness.c` (grader), `type` (`function` = harness + candidate source compiled
  together; `program` = candidate binary, harness receives its path as `argv[1]`),
  optional `candidate_file` (manifest of the expected candidate file(s)).
- `refs/<name>.c` — reference solution per subject (a legal learning example).
- `tester/exam.c` — exam controller (random choice per level, time check,
  `state/exam.state`, result files).
- `tester/testlib.h` — test library (assert norm, `tl_run_prog`, `tl_read_file`).
- `run_tests.sh` — runs the complete suite against the `refs/` solutions.

</details>

---

**↩ [Back to Exam Suite](../README.md)** · good luck! 🍀
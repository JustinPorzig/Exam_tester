# C Exam Simulator

Self-contained exam environment for the Rank 02 C pool (41 subjects incl. `ft_putstr`).
Removed from the original exam pool (no longer part of it): `print_bits`,
`reverse_bits`, `swap_bits`, `is_power_of_2`, `max`, `ft_atoi_base`, `hidenp`,
`lcm`, `paramsum`, `pgcd`, `print_hex`, `tab_mult`, `fprime`, `options`, `rev_wstr`.

4 levels à 1 random question, 25 points per question, all-or-nothing grading,
3-hour overall timer. The total score is **always 100 points — no matter how many
levels** you pass (here: 4 levels à 25).

## Layout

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

## Usage

```sh
make verify   # = ./run_tests.sh  →  PASS=41 FAIL=0 SKIP=0
make exam     # = ./start_exam.sh → start the exam (live timer runs automatically)
make clean    # remove state/work + results
```

Exam options via environment: `EXAM_LANG=de|en` (default `de`), `EXAM_TIME=<sec>`
(default 10800 = 3 h), `EXAM_CFLAGS="<flags>"`, `EXAM_FORCE_LEVEL1..4=<subject>`
(for practice/debugging; only accepted if the subject exists).

Flow: per level one question is chosen at random, the assignment is displayed, the
candidate writes code in `state/work/levelN/<subject>/`, and pressing **ENTER**
grades it. **Unlimited attempts per level** — only RICHTIG (correct) advances to the
next level; `q` quits. After 4 passed levels (or time-out / SIGALRM / abort)
`state/result_<stamp>.txt` is written.

## Note on compiler flags

`run_tests.sh` compiles with `gcc -Wall -Wextra -Werror -O2`; the exam controller
uses `EXAM_CFLAGS` (default `-Wall -Wextra -Werror`, see `tester/exam.c`) for
harness **and** candidate code. `start_exam.sh` and `tester/Makefile` build the
controller code itself with `-Wall -Wextra -Werror -O2`.

## A new run clears old attempts

When starting an exam (`make exam` / `start_exam.sh` / `tester/exam` directly), the
controller automatically removes the previous state: `state/work/`,
`state/exam.state` and all `state/result_*.txt`. Every run therefore starts with an
empty workspace — old candidate files from a previous attempt cannot be graded
unintentionally.
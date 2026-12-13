# Exam Suite — Three Exam Simulators in One Folder (C & Python)

A self-contained collection of **three independent exam simulators** with a single
selection launcher, modeled after the **42exam.net** exam ranks: the C pool,
the Python Basic pool and the Python Medium pool.
Every subdirectory is a complete, standalone project (`start_exam.sh` / `Makefile` /
`run_tests.sh`) — you can also copy a single one elsewhere and use it
on its own.

| Folder | Exam | Levels | Language | Subjects |
|---|---|---|---|---|
| `c_exam/` | **C Exam** | 4 | C | 41 |
| `python_basic/` | **Python Basic Exam** | 6 | Python | 14 |
| `python_medium/` | **Python Medium Exam** | 4 | Python | 7 |

## Requirements

- **bash** and standard coreutils (Linux, macOS, WSL)
- **gcc** + **make** for the C exam
- **Python ≥ 3.8** for the Python exams (no third-party packages needed)
- A terminal with ANSI support for the live countdown (VS Code terminal, GNOME
  Terminal, iTerm2, …). When output is piped or redirected, the timer stays silent.

## Quick start

```bash
git clone (https://github.com/JustinPorzig/Exam_tester.git)   # or download & unpack the ZIP
cd exam-suite
./start.sh
```

The interactive menu offers: `1` = C Exam, `2` = Python Basic, `3` = Python Medium,
`verify` = check all three environments, `0`/quit = exit. You can also start an exam
directly without the menu: `./start.sh 1`, `./start.sh 2`, `./start.sh 3`,
`./start.sh verify`.

## Switching the assignment language (DE/EN)

Every subject ships its assignment in **German** (`assignment_de.txt`) and
**English** (`assignment_en.txt`). The language is set with the environment
variable `EXAM_LANG` — the default is **German** (`de`):

```bash
EXAM_LANG=en ./start.sh        # menu, assignments in English
EXAM_LANG=de ./start.sh        # menu, assignments in German (default)
EXAM_LANG=en ./start.sh 1      # start the C exam directly, in English
```

Or export it once for the whole shell session:

```bash
export EXAM_LANG=en
./start.sh
```

`start.sh` passes `EXAM_LANG` through to all three exams, and each sub-project
accepts it directly as well (e.g. `EXAM_LANG=en c_exam/start_exam.sh`).
Note: only the **assignments** switch language — the exam runtime messages
(RICHTIG/FALSCH, GESAMT, timer line) are currently German.

## What YOU have to do (how an exam run works)

1. **Start** an exam — via the menu (`./start.sh`) or directly (`./start.sh 1|2|3`).
   A live countdown appears automatically on the last terminal row.
2. **Read** the assignment for level 1. It is shown in German or English — see
   **Switching the assignment language** below (default `de`; every subject ships
   both versions).
3. **Write** your solution in the workspace path the exam prints for you
   (`state/work/levelN/<subject>/…`). The expected file name(s) are listed in the
   assignment (`candidate_file` manifest).
4. **Press ENTER** to submit your answer. The exam grades it immediately:
   **RICHTIG** (correct) → next level; **FALSCH** (wrong) → you may try again —
   **as often as you want**.
5. **Quit** any time with `q`. The overall timer (default 3 hours) ends the exam
   automatically when it expires.
6. Your **result** is written to `state/result_<timestamp>.txt`.

## Rules (identical for all three exams)

- **The total score is always 100 — no matter how many levels** you pass
  (C: 4×25, Python Basic: 4×17+2×16, Python Medium: 4×25).
- **Unlimited attempts per level** — the exam only continues on a correct answer;
  it never ends automatically after a single submission (not even on the last level).
- 3-hour overall timer across all levels (`EXAM_TIME=<seconds>` to change), `q` = quit.
- All-or-nothing grading per question; every finished run saves a result file.
- A new exam run automatically clears the previous state (`state/work/`,
  `state/exam.state`, `state/result_*.txt`) — every attempt starts empty.
- `EXAM_FORCE_LEVELn=<subject>` forces a specific subject (only accepted if it
  exists) — useful for practicing or debugging a single exercise.

## Live timer (automatic)

The countdown starts **automatically with the exam** and runs as a status line on the
last terminal row, refreshed **every second**:
`⏳ Verbleibende Zeit: HH:MM:SS | Level x/y bewertet | Punkte: z/100`.
Your exam input is never affected — the status row is reserved via an ANSI scroll
region, and the timer is killed cleanly when the exam ends (no orphan processes).

## Environment variables

All variables are passed through by `start.sh` and work in every sub-project:

| Variable | Default | Effect |
|---|---|---|
| `EXAM_LANG` | `de` | assignment language (`de`/`en`) |
| `EXAM_TIME` | `10800` | overall timer in seconds (3 h) |
| `EXAM_CFLAGS` | `-Wall -Wextra -Werror` | C exam only: extra compiler flags for harness **and** candidate |
| `EXAM_FORCE_LEVEL1..6` | – | force a specific subject directory (only if it exists) |

## Verify your environment

```bash
./start.sh verify
```

This runs the test suite of all three exams against the reference solutions in
`refs/`. Expected result: C → `PASS=41 FAIL=0 SKIP=0`, Python Basic →
`PASS=14 FAIL=0 SKIP=0`, Python Medium → `PASS=7 FAIL=0 SKIP=0`.
Per project you can also run `make verify` (or `./run_tests.sh`) directly.

## Project layout

```
Exam_suite/
├── start.sh                  # selection launcher (menu or direct args)
├── README.md
├── c_exam/            # C exam — see its README.md
│   ├── start_exam.sh         # exam entry point (with automatic live timer)
│   ├── Makefile              # make exam / verify / clean
│   ├── run_tests.sh
│   ├── subjects/level1..4/<name>/   # assignment_de/en.txt, harness.c, type, candidate_file
│   ├── refs/<name>.c         # reference solutions
│   └── tester/               # exam controller (exam.c) + test library (testlib.h)
├── python_basic/      # Python Basic exam — same layout,
│                             # harness.py / exam.py / testlib.py instead
└── python_medium/     # Python Medium exam — same layout
```

## Notes

- **Reference solutions** live in `refs/` (one per subject). They are legal
  learning examples — the Python harnesses intentionally do **not** enforce the
  "forbidden functions" rules of some assignments (scanning source code for bans
  would be error-prone), but the references follow them.
- Runtime messages of the exam controllers (RICHTIG/FALSCH, GESAMT, timer line)
  are currently in German; the assignments themselves are available in German and
  English (`EXAM_LANG`).
- Each sub-project is fully self-contained and has its own `README.md` with the
  list of its subjects and project-specific details.

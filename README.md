<div align="center">

# 🎓 Exam Suite

### Three self-contained 42-exam-style simulators — C · Python Basic · Python Medium

[![Modeled after](https://img.shields.io/badge/modeled%20after-42exam.net-2c3e50?style=flat-square)](https://42exam.net)
![C exam](https://img.shields.io/badge/C%20exam-41%20subjects-00599C?style=flat-square)
![Python](https://img.shields.io/badge/Python-14%20%2B%207%20subjects-3776AB?style=flat-square&logo=python&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20WSL-lightgrey?style=flat-square)
![Score](https://img.shields.io/badge/total%20score-always%20100-brightgreen?style=flat-square)

</div>

> **Every sub-project is fully standalone** — copy `c_exam/` (or either Python exam)
> somewhere else and it keeps working on its own. The suite is modeled after the exam
> ranks of [42exam.net](https://42exam.net): the C pool, the Python Basic pool and
> the Python Medium pool.

## 📚 What's inside

| Folder | Exam | Levels | Score split | Subjects |
|---|---|---|---|---|
| `c_exam/` | **C Exam** | 4 | 4 × 25 = **100** | **41** |
| `python_basic/` | **Python Basic Exam** | 6 | 4 × 17 + 2 × 16 = **100** | **14** |
| `python_medium/` | **Python Medium Exam** | 4 | 4 × 25 = **100** | **7** |

Each sub-project ships with its own `README.md` (full subject list + project-specific details).

## ✨ Features

- 🎲 **Random question per level** — levels unlock sequentially
- 🔁 **Unlimited attempts** per level — the exam only advances on a correct answer
- 🎯 **Always exactly 100 points**, no matter how many levels an exam has
- ⏱️ **3-hour global timer** + automatic live countdown in the last terminal row
- 🌍 **DE / EN assignments + UI texts** for every subject — interactive choice at startup (`EXAM_LANG` override)
- 🧮 **All-or-nothing grading** per question — every finished run saves a result file
- 🧹 **Fresh state on every run** — the previous attempt is wiped automatically
- 📁 **Fixed write folder** — `<exam>/WORK` is a symlink to the current level's workspace, re-pointed per level
- 🖊 **Editor automation** — opens your `$EDITOR` (or VS Code via `--wait`) per level (`EXAM_OPEN_EDITOR=1`)
- 🔧 **`EXAM_FORCE_LEVELn=<subject>`** — practice a single exercise on demand
- ✅ **Built-in self-check** — `./start.sh verify` runs all 62 reference test suites

## 🧰 Requirements

- **bash** + standard coreutils (Linux, macOS, WSL)
- **gcc** + **make** for the C exam
- **Python ≥ 3.8** for the Python exams (no third-party packages)
- an ANSI-capable terminal for the live countdown (VS Code, GNOME Terminal, iTerm2, …) —
  when output is piped or redirected, the timer stays silent

## 🚀 Quick start

```bash
git clone https://github.com/JustinPorzig/Exam_tester.git
cd Exam_tester
./start.sh
```

> Prefer a ZIP? *Code → Download ZIP* works just as well — unpack and run `./start.sh`.

The launcher menu — or start an exam directly with `./start.sh 1|2|3` / `./start.sh verify`:

```text
  Aufgabensprache / Assignment language – [D]eutsch / [E]nglish (Standard: D): e

============================================================
  EXAM SUITE – Bitte Prüfung wählen:
============================================================
   1) C Exam         – 4 Level, C-Pool      (41 Subjects)
   2) Python Basic   – 6 Level, Python-Pool (14 Subjects)
   3) Python Medium  – 4 Level, Python-Pool (7 Subjects)
   4) Test-Suiten aller Exame prüfen (verify)
   5) Subject-Pools pro Level anzeigen (--list)
   0) Beenden
------------------------------------------------------------
  (Live-Timer als Statuszeile läuft automatisch mit – jede Sekunde)
  (Aufgabensprache: en – wechseln: EXAM_LANG=en|de ./start.sh)
============================================================
  Auswahl:
```

Menu options: `1` C Exam · `2` Python Basic · `3` Python Medium · `4` verify all three · `5` list subject pools · `0`/`q` quit.

## 🖊 Wo schreibe ich? / Where do I write?

Each exam provides a **fixed write folder**: `<exam>/WORK` is a symlink to the
current level's workspace (`state/work/levelN/<subject>`) and is re-pointed with
every level — so there is always exactly one obvious place to write:

```bash
cd c_exam/WORK        # ← same path for every level (Level 1, 2, 3, …)
```

- **Editor automation:** `EXAM_OPEN_EDITOR=1` opens your editor automatically for
  every level (without it, you are asked once: „Editor öffnen? [J/n]").
  Order: `$EXAM_EDITOR` → `$VISUAL` → `$EDITOR` → fallback nano/vim/vi.
  VS Code users: `EXAM_EDITOR=code` uses `code --wait` (blocks until save+close).
  Note: the 3 h timer keeps running during an editor session (by design).
- **Prompt with status:** `[L1/4 ⏱02:59:41] >>>` shows level and time left.
- **Colors:** CORRECT green / WRONG red — only on a real TTY and without
  `NO_COLOR`; piped output stays plain.
- **Screen per level:** from level 2 on, the screen is cleared before each new
  level (one task at a time). Disable: `EXAM_CLEAR_SCREEN=0`.
- **Abort safety:** `q` now asks for confirmation ([j/N]) — no more instant quit.
- **Persistent settings:** `~/.config/exam-tester/config` (KEY=VALUE, e.g.
  `EXAM_LANG=en`, `EXAM_TIME=10800`, `EXAM_OPEN_EDITOR=0`). Environment
  variables always win over the file.
- **Subject overview:** `./start.sh --list` (or menu option `5`) shows all
  pools per level.

## 🌍 Switching the language (DE/EN)

Every subject ships its assignment in **German** (`assignment_de.txt`) and
**English** (`assignment_en.txt`).

**Interactive (default):** `start.sh` asks once per run which language the
assignments should use —

```text
  Aufgabensprache / Assignment language – [D]eutsch / [E]nglish (Standard: D):
```

press **D** (or just Enter) for German, **E** for English. The choice applies to
every exam started from that run.

**Non-interactive:** set `EXAM_LANG` in the environment — when it is already set,
the question is skipped (handy for scripts, CI, or direct exam starts):

```bash
EXAM_LANG=en ./start.sh        # menu, assignments in English (no question)
EXAM_LANG=de ./start.sh        # menu, assignments in German
EXAM_LANG=en ./start.sh 1      # start the C exam directly, in English
export EXAM_LANG=en && ./start.sh
```

`start.sh` passes `EXAM_LANG` through to all three exams, and each sub-project
accepts it directly as well (e.g. `EXAM_LANG=en c_exam/start_exam.sh`).
Note: the language choice also switches all **UI texts** — start-menu, exam
banner/rules, grading lines (CORRECT/WRONG, TOTAL), the timer status line and
the final summary follow `EXAM_LANG` (e.g. `EXAM_LANG=en ./start.sh 1` starts
the C exam directly with an English prompt and English UI).

## 🎮 How an exam run works

```text
assignment ──▶ your solution ──▶ ENTER ──▶ RICHTIG ✓ ──▶ next level
                                        └──▶ FALSCH ✗ ──▶ retry (unlimited)
```

1. **Start** an exam — via the menu (`./start.sh`) or directly (`./start.sh 1|2|3`).
   A live countdown appears automatically on the last terminal row.
2. **Read** the assignment for level 1. It is shown in German or English — see
   **Switching the assignment language** above (default `de`; every subject ships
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

## 📏 Rules (identical for all three exams)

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

## ⏱️ Live timer (automatic)

The countdown starts **automatically with the exam** and runs as a status line on the
last terminal row, refreshed **every second**:
`⏳ Verbleibende Zeit: HH:MM:SS | Level x/y bewertet | Punkte: z/100`.
Your exam input is never affected — the status row is reserved via an ANSI scroll
region, and the timer is killed cleanly when the exam ends (no orphan processes).

## 🔧 Environment variables

All variables are passed through by `start.sh` and work in every sub-project:

| Variable | Default | Effect |
|---|---|---|
| `EXAM_LANG` | `de` | assignment language (`de`/`en`) — `start.sh` asks interactively when unset |
| `EXAM_TIME` | `10800` | overall timer in seconds (3 h) |
| `EXAM_CFLAGS` | `-Wall -Wextra -Werror` | C exam only: extra compiler flags for harness **and** candidate |
| `EXAM_FORCE_LEVEL1..6` | – | force a specific subject directory (only if it exists) |

## ✅ Verify your environment

```bash
./start.sh verify
```

This runs the test suite of all three exams against the reference solutions in
`refs/`. Expected result: C → `PASS=41 FAIL=0 SKIP=0`, Python Basic →
`PASS=14 FAIL=0 SKIP=0`, Python Medium → `PASS=7 FAIL=0 SKIP=0`.
Per project you can also run `make verify` (or `./run_tests.sh`) directly.

## 📁 Project layout

<details>
<summary>Directory tree (click to expand)</summary>

```text
Exam_tester/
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

</details>

## 📝 Notes

- **Reference solutions** live in `refs/` (one per subject). They are legal
  learning examples — the Python harnesses intentionally do **not** enforce the
  "forbidden functions" rules of some assignments (scanning source code for bans
  would be error-prone), but the references follow them.
- Runtime messages of the exam controllers (RICHTIG/FALSCH, GESAMT, timer line)
  are currently in German; the assignments themselves are available in German and
  English (`EXAM_LANG`).
- Each sub-project is fully self-contained and has its own `README.md` with the
  list of its subjects and project-specific details.

---

<div align="center">

**Good luck with your exams!** 🍀

*Modeled after the exam ranks of [42exam.net](https://42exam.net) — built for practice,
not affiliated with the official 42 exam.*

</div>

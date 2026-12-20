<div align="center">

# 🎓 Exam Suite

### Five self-contained 42-exam-style simulators — C · Python Basic · Python Medium · Challenging Python · In Depth Python

[![Modeled after](https://img.shields.io/badge/modeled%20after-42exam.net-2c3e50?style=flat-square)](https://42exam.net)
![C exam](https://img.shields.io/badge/C%20exam-38%20subjects-00599C?style=flat-square)
![Python](https://img.shields.io/badge/Python-39%20subjects-3776AB?style=flat-square&logo=python&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20WSL-lightgrey?style=flat-square)
![Score](https://img.shields.io/badge/total%20score-always%20100-brightgreen?style=flat-square)

</div>

> **Every exam is fully standalone** — copy `Data/<exam>/` somewhere else and it
> keeps working on its own. The suite is modeled after the exam ranks of
> [42exam.net](https://42exam.net): the C pool, the Python Basic pool, the
> Python Medium pool, the Challenging Python pool and the In Depth Python pool.

## Contents

- [📚 What's inside](#-whats-inside)
- [🧩 Subject pools](#-subject-pools)
- [📚 Study sheets](#-study-sheets)
- [✨ Features](#-features)
- [🧰 Requirements](#-requirements)
- [🚀 Quick start](#-quick-start)
- [🖊 Where do I write?](#-where-do-i-write)
- [🌍 Switching the language (DE/EN)](#-switching-the-language-deen)
- [🎮 How an exam run works](#-how-an-exam-run-works)
- [📊 Error analysis](#-error-analysis)
- [📏 Rules](#-rules-identical-for-all-five-exams)
- [⏱️ Time display](#-time-display)
- [🔧 Environment variables](#-environment-variables)
- [✅ Verify your environment](#-verify-your-environment)
- [📁 Project layout](#-project-layout)
- [🛠 Regenerating the challenging/indepth suites](#-regenerating-the-challengingindepth-suites)
- [❓ FAQ / Troubleshooting](#-faq--troubleshooting)
- [📝 Notes](#-notes)
- [License](#license)

## 📚 What's inside

| Exam | Levels | Score split | Subjects | Start |
|---|---|---|---|---|
| **C Exam** (`Data/c_exam/`) | 4 | 4 × 25 = **100** | **38** | `./start.sh 1` |
| **Python Basic Exam** (`Data/python_basic/`) | 6 | 4 × 17 + 2 × 16 = **100** | **14** | `./start.sh 2` |
| **Python Medium Exam** (`Data/python_medium/`) | 4 | 4 × 25 = **100** | **7** | `./start.sh 3` |
| **Challenging Python** (`Data/challenging_python/`) | 3 | 2 × 34 + 1 × 32 = **100** | **9** | `./start.sh 4` |
| **In Depth Python** (`Data/indepth_python/`) | 2 | 2 × 50 = **100** | **9** | `./start.sh 5` |

One entry point for everything: [`start.sh`](start.sh) — menu, direct start, verify.
The per-exam `Makefile`s inside `Data/<exam>/` and the root `Makefile` are just
conveniences (`make c` / `make pybasic` / `make pymedium` / `make challenging` /
`make indepth` / `make verify` / `make clean`).

## 🧩 Subject pools

<details>
<summary>⚙️ C Exam — 38 subjects (4 levels)</summary>

| Level | Subjects |
|-------|----------|
| 1 | first_word, fizzbuzz, ft_putstr, ft_strcpy, ft_strlen, ft_swap, repeat_alpha, rev_print, rot_13, rotone, search_and_replace, ulstr |
| 2 | alpha_mirror, ft_atoi, ft_strcmp, ft_strcspn, ft_strdup, ft_strpbrk, ft_strrev, ft_strspn, inter, last_word, union, wdmatch |
| 3 | epur_str, expand_str, ft_list_size, ft_range, ft_rrange, rstr_capitalizer, str_capitalizer |
| 4 | flood_fill, ft_itoa, ft_list_foreach, ft_list_remove_if, ft_split, sort_int_tab, sort_list |

</details>

<details>
<summary>🐍 Python Basic — 14 subjects (6 levels)</summary>

| Level | Subjects |
|-------|----------|
| 1 | py_bracket_validator, py_cryptic_sorter |
| 2 | py_echo_validator, py_mirror_matrix |
| 3 | py_hidenp, py_inter, py_number_base_converter, py_pattern_tracker |
| 4 | py_anagram, py_shadow_merge, py_string_permutation_checker |
| 5 | py_string_sculptor, py_twist_sequence |
| 6 | py_whisper_cipher |

</details>

<details>
<summary>🐍 Python Medium — 7 subjects (4 levels)</summary>

| Level | Subjects |
|-------|----------|
| 1 | py_array_rotation_detector, py_constellation_mapper |
| 2 | py_list_intersection_finder, py_merge_sorted_lists |
| 3 | py_palindrome_partitioner, py_package_dependency_resolver |
| 4 | py_sliding_window_maximum |

</details>

<details>
<summary>🐍 Challenging Python — 9 subjects (3 levels)</summary>

| Level | Subjects |
|-------|----------|
| 1 | py_compress_decompress, py_graph_cycle_detector, py_nebular_compressor, py_room_scheduler, py_union_find_class |
| 2 | py_island_matrix_counter, py_prism_detector |
| 3 | py_spiral_matrix, py_word_ladder |

</details>

<details>
<summary>🐍 In Depth Python — 9 subjects (2 levels)</summary>

| Level | Subjects |
|-------|----------|
| 1 | pack_strings, prefix_dictionary, redundant_link, task_order, trie_autocomplete |
| 2 | bridge_finder, cache_keeper, min_heap, union_find_system |

</details>

## 📚 Study sheets

`Docs/studysheets/` contains learning material for the four Python pools: per pool
a `STUDYSHEET.md` (delta overview of the built-ins the respective exam introduces)
and a `PYTHON_BUILTINS_INTERNALS.py` (re-implementations of the relevant built-ins).
Source: study sheets from the public repo [Telal/Exam-42](https://codeberg.org/Telal/Exam-42),
reproduced here with attribution — see [Docs/studysheets/README.md](Docs/studysheets/README.md).
They are **not** part of any grading. Grading is style-agnostic — see **Notes** below.

## ✨ Features

- 🎲 **Random question per level** — levels unlock sequentially
- 🔁 **Unlimited attempts** per level — the exam only advances on a correct answer
- 🎯 **Always exactly 100 points**, no matter how many levels an exam has
- ⏱️ **3-hour global timer** — time left in the level prompt (`[L1/4 ⏱02:59:26 ●○○○ 0/100]`, timer colored green → yellow → red as time runs out)
- 🌍 **DE / EN assignments + UI texts** for every subject — interactive choice at startup (`EXAM_LANG` override)
- 🧮 **All-or-nothing grading** per question — every finished run saves a result file
- 🧹 **Fresh state on every run** — the previous attempt is wiped automatically
- 📁 **Central candidate folder** — all candidate code lives in `<repo>/WORK/<exam>/` (created at runtime, one folder per exam)
- 📝 **Edit in a second terminal or VS Code** — the exam prints the workspace folder per level
- 🔧 **`EXAM_FORCE_LEVELn=<subject>`** — practice a single exercise on demand
- ✅ **Built-in self-check** — `./start.sh verify` runs all 77 reference test suites
- 🧪 **Prototype prefill** — function-type subjects start with the function signature from the assignment as line 1 of your file (program-type subjects start empty)
- 📚 **Candidate-written list headers** — the `ft_list*` subjects expect you to write `ft_list.h` yourself (empty placeholder is created; `sort_list` uses the tester-provided `list.h`)
- ⚖️ **Weighted C selection** — subjects with a `weight` file (≥1, default 1) are drawn more often in the C exam
- ⏳ **Grading timeout** — infinite loops in graded code are killed after `EXAM_GRADE_TIMEOUT` seconds (default 120) → 0 points, exam continues
- 🛑 **Ctrl+C asks first** — aborting always requires confirmation ([j/N]); build artifacts stay hidden in `<workspace>/.build/`

## 🧰 Requirements

- **bash** + standard coreutils (Linux, macOS, WSL)
- **gcc** + **make** for the C exam
- **Python ≥ 3.8** for the Python exams (no third-party packages)
- an ANSI-capable terminal for colors (VS Code, GNOME Terminal, iTerm2, …) —
  when output is piped or redirected, colors are suppressed

## 🚀 Quick start

```bash
git clone https://github.com/JustinPorzig/Exam_tester.git
cd Exam_tester
./start.sh
```

> Prefer a ZIP? *Code → Download ZIP* works just as well — unpack and run `./start.sh`.
>
> **Bash completion** for `start.sh` is bundled: `source tools/completion/exam-tester.bash`
> then press TAB after `./start.sh `.

The launcher menu — or start an exam directly with `./start.sh 1..5` / `./start.sh verify`:

```text
  Aufgabensprache / Assignment language – [D]eutsch / [E]nglish (Standard: E; nur d/e): e

============================================================
  EXAM SUITE – Please choose an exam:
============================================================
   1) C Exam             – 4 levels, C pool      (38 subjects)
   2) Python Basic       – 6 levels, Python pool (14 subjects)
   3) Python Medium      – 4 levels, Python pool (7 subjects)
   4) Challenging Python – 3 levels, Python pool (9 subjects)
   5) In Depth Python    – 2 levels, Python pool (9 subjects)
   6) Run all exam test suites (verify)
   7) List subject pools per level (--list)
   8) Reset attempt state (state/, WORK/; analytics kept)
   0) Quit
------------------------------------------------------------
  (Time left is shown in the level prompt, e.g. [L1/4 ⏱02:59:26 ●○○○ 0/100])
  (Assignment language: en – change: EXAM_LANG=en|de ./start.sh)
  (Error reports: state/reports/c_exam_errors.md · python_errors.md – updated after each exam)
============================================================
  Choice:
```

Menu options: `1` C Exam · `2` Python Basic · `3` Python Medium · `4` Challenging Python · `5` In Depth Python · `6` verify all five · `7` list subject pools · `8` reset exam state · `0`/`q` quit.

## 🖊 Where do I write?

Candidate code is stored **centrally at the repo root**: `WORK/<exam>/` — one
folder per exam; the level sub-folders (`levelN/<subject>`) appear as you
advance. There is exactly one obvious place to write:

```bash
cd WORK/c_exam         # ← fixed folder; level sub-folders per level
```

> Store the code elsewhere? Export `EXAM_WORK_ROOT=<dir>` before starting —
> `start.sh` honours it (default: `<repo>/WORK/<exam>`).

- **Where to edit:** in a second terminal (vim/nano/…) or VS Code — open the
  workspace folder that the exam prints per level (`📁 Your folder`).
  The exam terminal only grades: write your code, press ENTER.
  Note: the 3 h timer keeps running while you edit (by design).
- **Prompt with status:** `[L1/4 ⏱02:59:41 ●○○○ 0/100] >>>` shows level, time left (green/yellow/red), progress dots and the score so far.
- **Colors:** CORRECT green / WRONG red — only on a real TTY and without
  `NO_COLOR`; piped output stays plain.
- **Screen per level:** from level 2 on, the screen is cleared before each new
  level (one task at a time). Disable: `EXAM_CLEAR_SCREEN=0`.
- **Abort safety:** `q` and Ctrl+C ask for confirmation ([j/N]) — no more instant quit.
- **Persistent settings:** `~/.config/exam-tester/config` (KEY=VALUE, e.g.
  `EXAM_LANG=en`, `EXAM_TIME=10800`, `EXAM_CLEAR_SCREEN=0`). Environment
  variables always win over the file.
- **Subject overview:** `./start.sh --list` (or menu option `7`) shows all
  pools per level.

## 🌍 Switching the language (DE/EN)

Every subject ships its assignment in **German** (`assignment_de.txt`) and
**English** (`assignment_en.txt`).

**Interactive (default):** `start.sh` asks once per run which language the
assignments should use —

```text
  Aufgabensprache / Assignment language – [D]eutsch / [E]nglish (Standard: E; nur d/e):
```

press **d** for German, **e** for English. The choice is **strict**: only `d`/`D`
and `e`/`E` are accepted — anything else prints an error and asks again. Default
(and EOF / no interactive terminal): **English**. The choice applies to
every exam started from that run.

**Non-interactive:** set `EXAM_LANG` in the environment — when it is already set,
the question is skipped (handy for scripts, CI, or direct exam starts). Values
other than `de`/`en` (case-insensitive) are rejected with an error (exit 2):

```bash
EXAM_LANG=en ./start.sh        # menu, assignments in English (no question)
EXAM_LANG=de ./start.sh        # menu, assignments in German
EXAM_LANG=en ./start.sh 1      # start the C exam directly, in English
export EXAM_LANG=en && ./start.sh
```

`start.sh` passes `EXAM_LANG` through to all five exams — the controllers read
it directly (e.g. `EXAM_LANG=en ./start.sh 1` for the C exam in English).
Note: the language choice also switches all **UI texts** — start-menu, exam
banner/rules, grading lines (CORRECT/WRONG, TOTAL), the time-left display and
the final summary follow `EXAM_LANG` (e.g. `EXAM_LANG=en ./start.sh 1` starts
the C exam directly with an English prompt and English UI).

## 🎮 How an exam run works

```text
assignment ──▶ your solution ──▶ ENTER ──▶ CORRECT ✓ ──▶ next level
                                         └──▶ WRONG ✗ ──▶ retry (unlimited)
```
(The German UI shows `RICHTIG`/`FALSCH` instead of `CORRECT`/`WRONG`.)

1. **Start** an exam — via the menu (`./start.sh`) or directly (`./start.sh 1..5`).
   The time left is shown in the level prompt (`[L1/4 ⏱02:59:26 ●○○○ 0/100] >>>`).
2. **Read** the assignment for level 1. It is shown in German or English — see
   **Switching the assignment language** above (default `en`; every subject ships
   both versions).
3. **Write** your solution in the workspace path the exam prints for you
   (`WORK/<exam>/levelN/<subject>/…`). The expected file name(s) are listed in the
   assignment (`candidate_file` manifest).
4. **Press ENTER** to submit your answer. The exam grades it immediately:
   **CORRECT** ✓ → next level; **WRONG** ✗ → you may try again —
   **as often as you want**.
5. **Quit** any time with `q`. The overall timer (default 3 hours) ends the exam
   automatically when it expires.
6. Your **result** is written to `state/result_<timestamp>.txt`.

## 📊 Error analysis

After every exam, two aggregated reports are refreshed automatically (git-ignored, under `state/`):

- `state/reports/c_exam_errors.md` — all C exams
- `state/reports/python_errors.md` — all four Python exams

They aggregate every grading attempt per subject: attempts, correct/incorrect/timeouts,
success rate, current streak and top failure reasons — the more exams you take, the richer
the reports get. At the end of each exam (also on timeout/abort), identical consecutive
event lines are compacted into one line with an `Nx` counter (e.g. `8x compile-error` =
8 identical failures), so the append-only logs (Markdown tables) stay readable. All events persist;
reset = delete `state/analytics/*.md`.

**Streak rule:** a subject answered correctly 10× in a row without any wrong attempt gets
~10× less selection weight (×0.1) at subsequent exam starts — mastered subjects appear less
often. The first wrong attempt resets the streak. Data source: append-only event logs
`state/analytics/*.md`; regenerate manually with `make reports` (also runs automatically
via `./start.sh` after each exam).

Right after each exam, `start.sh` also prints a **one-line summary** per suite
(exams, attempts, ✓/✗/⏰, average score, top failure reasons) — the same data on
demand: `python3 tools/error_report.py --summary`. The `--list` output
(`./start.sh --list`) additionally marks mastered subjects with a 🔥xN streak
badge.

Event log lines are Markdown table rows (`time | suite | level | subject | result | reason`)
with human-readable timestamps (`YYYY-MM-DD HH:MM:SS`) and status icons in `result`
(✅ PASS · ❌ FAIL · ⏰ TIMEOUT · 🏁 EXAM_END). The `EXAM_END` reason names how the exam
ended: `🛑 aborted` (q / Ctrl+C), `⏰ time limit reached`, or `score=…;done=…` (finished).
Details: [tools/README.md](tools/README.md).

## 📏 Rules (identical for all five exams)

- **The total score is always 100 — no matter how many levels** you pass
  (C: 4×25, Python Basic: 4×17+2×16, Python Medium: 4×25,
  Challenging Python: 2×34+1×32, In Depth Python: 2×50).
- **Unlimited attempts per level** — the exam only continues on a correct answer;
  it never ends automatically after a single submission (not even on the last level).
- 3-hour overall timer across all levels (`EXAM_TIME=<seconds>` to change), `q` = quit.
- All-or-nothing grading per question; every finished run saves a result file.
- A new exam run automatically clears the previous attempt (the exam's folder
  under `WORK/`, `state/exam.state`; old `state/result_*.txt` files are moved
  to `state/history/` as a permanent record) — starts empty.
- `EXAM_FORCE_LEVELn=<subject>` forces a specific subject — validated against
  that level's subject pool; an unknown name prints a warning and falls back to
  a random subject. Useful for practicing or debugging a single exercise.

## ⏱️ Time display

The time left is shown **once** — in the exam's own level prompt:
`[L1/4 ⏱02:59:26 ●○○○ 0/100] >>>`. The timer is colored green (≥ 50 % time
left), yellow (≥ 20 %) and red + bold (< 20 %); at 25 % and 10 % remaining
time a one-off warning line (with terminal bell) reminds you to pick up the
pace. There is no separate status line: concurrent writers on
the same terminal would interleave with exam output (merged lines, cursor jumps).
The 3 h timer runs continuously — also while you edit in a second terminal or
VS Code (by design: realistic exam conditions).

## 🔧 Environment variables

All variables are passed through by `start.sh` and work in every exam:

| Variable | Default | Effect |
|---|---|---|
| `EXAM_LANG` | `en` | assignment language (`de`/`en`, strict) — `start.sh` asks interactively when unset; invalid values → error + exit 2 |
| `EXAM_TIME` | `10800` | overall timer in seconds (3 h) |
| `EXAM_GRADE_TIMEOUT` | `120` | timeout per grading run in seconds (kills infinite loops → 0 points, exam continues) |
| `EXAM_CFLAGS` | `-Wall -Wextra -Werror` | C exam only: extra compiler flags for harness **and** candidate |
| `EXAM_WORK_ROOT` | `<repo>/WORK/<exam>` | candidate-code storage — set per exam by `start.sh`; export to override |
| `EXAM_CLEAR_SCREEN` | `1` | clear the screen between levels (from level 2 on); `0` disables |
| `EXAM_FORCE_LEVELn` | – | force a single subject for level `n` (e.g. `EXAM_FORCE_LEVEL1=first_word`; validated against the subject pool) |

> **All options at a glance:** `./start.sh --help` (or `-h`) prints a compact
> bilingual overview of every CLI argument, environment variable, and the
> persistent config file (`~/.config/exam-tester/config`).

## ✅ Verify your environment

```bash
./start.sh verify
```

This runs the test suite of all five exams against the reference solutions in
`refs/`. Expected result: C → `PASS=38 FAIL=0 SKIP=0`, Python Basic →
`PASS=14 FAIL=0 SKIP=0`, Python Medium → `PASS=7 FAIL=0 SKIP=0`,
Challenging Python → `PASS=9 FAIL=0 SKIP=0`, In Depth Python →
`PASS=9 FAIL=0 SKIP=0`.
Per exam you can also run `make verify` (or `./run_tests.sh`) directly from
inside `Data/<exam>/`.

## 📁 Project layout

<details>
<summary>Directory tree (click to expand)</summary>

```text
Exam_tester/
├── start.sh                  # THE entry point (menu or direct args)
├── Makefile                  # convenience: make c / pybasic / pymedium / challenging / indepth / verify / reports / clean
├── README.md                 # main documentation (see also tools/README.md, Docs/studysheets/)
├── LICENSE                   # MIT
├── .gitignore
├── Data/
│   ├── c_exam/              # C exam (4 levels, 38 subjects)
│   │   ├── Makefile         # make exam / verify / clean
│   │   ├── run_tests.sh
│   │   ├── subjects/level1..4/<name>/   # assignment_de/en.txt, harness.c, type, candidate_file, [weight]
│   │   ├── refs/<name>.c    # reference solutions
│   │   └── tester/          # exam controller (exam.c) + test library (testlib.h)
│   ├── python_basic/         # Python Basic exam — same layout,
│   ├── python_medium/        # Python Medium exam — same layout
│   ├── challenging_python/   # Challenging Python exam — same layout
│   └── indepth_python/       # In Depth Python exam — same layout
│                             # (harness.py / exam.py / testlib.py instead)
├── Docs/
│   └── studysheets/          # learning material (peer study sheets, attributed)
│       ├── README.md          # mapping: peer Exam-03..06 → our four Python pools
│       ├── python_basic/      # STUDYSHEET.md + PYTHON_BUILTINS_INTERNALS.py
│       ├── python_medium/     # ← peer Exam-04
│       ├── challenging_python/ # ← peer Exam-05
│       └── indepth_python/    # ← peer Exam-06
├── tools/                    # generator for the two new suites
│   ├── gen_exams.py          # regenerates challenging+indepth from data/*.json
│   ├── scrape_42exam.py      # re-scrapes subject data from 42exam.net
│   ├── harness_extra.py      # hand-checked extra test cases per subject
│   ├── error_report.py       # aggregates event logs → state/reports/*.md
│   ├── data/rank05.json      # scraped snapshot (Rank 05, 9 subjects)
│   ├── data/rank06.json      # scraped snapshot (Rank 06, 9 subjects)
│   └── README.md             # regeneration instructions + limitations
├── WORK/                     # candidate code per exam (created at runtime, git-ignored)
│   ├── c_exam/levelN/<subject>/
│   ├── python_basic/levelN/<subject>/
│   ├── python_medium/levelN/<subject>/
│   ├── challenging_python/levelN/<subject>/
│   └── indepth_python/levelN/<subject>/
└── state/                    # error analysis (git-ignored, per machine)
    ├── analytics/             # append-only event logs (Markdown tables), Nx-compacted (c_events.md · python_events.md)
    └── reports/               # c_exam_errors.md · python_errors.md (after each exam)
```

</details>

## 🛠 Regenerating the challenging/indepth suites

The two newest suites are generated from scraped 42exam.net data
(see [tools/README.md](tools/README.md)):

```sh
python3 tools/scrape_42exam.py   # optional: refresh data/rankNN.json
python3 tools/gen_exams.py       # regenerate both suites (idempotent)
make verify                      # sanity check afterwards
```

`refs/` (reference solutions) are hand-written and not generated; new
subjects scraped from the site need a few manual entries first — details in
`tools/README.md`.

## ❓ FAQ / Troubleshooting

- **No colors?** Colors need a real TTY and no `NO_COLOR` environment variable —
  piped or redirected output stays plain by design.
- **Reset the attempt state?** `./start.sh 8` (or `./start.sh reset`) wipes
  `state/exam.state`, the result files and `WORK/` of all five exams — the
  analytics/streak logs and `state/history/` are kept. To also reset the error
  analysis, delete `state/analytics/*.md`.
- **Switch the assignment language?** `EXAM_LANG=en|de ./start.sh` (or answer
  the startup question) — the choice also switches all UI texts.
- **My solution scored 0 despite looking fine?** An infinite loop or hang in
  graded code is killed after `EXAM_GRADE_TIMEOUT` seconds (default 120) →
  0 points, the exam continues.
- **Practice a single exercise?** `EXAM_FORCE_LEVELn=<subject> ./start.sh 1..5`
  (validated against that level's pool; unknown names warn and fall back to
  a random subject).
- **Store the candidate code somewhere else?** Export `EXAM_WORK_ROOT=<dir>`
  before starting.
- **Verify the installation?** `./start.sh verify` — expected: 77 passing
  reference test suites (38 C · 14 · 7 · 9 · 9).

## 📝 Notes

- **Reference solutions** live in `refs/` (one per subject). They are legal
  learning examples — the Python harnesses intentionally do **not** enforce the
  "forbidden functions" rules of some assignments (scanning source code for bans
  would be error-prone), but the references follow them.
- Runtime messages of the exam controllers follow `EXAM_LANG` (default English;
  the German UI shows RICHTIG/FALSCH, GESAMT and the timer line); the
  assignments themselves are available in German and English.
- Each exam under `Data/` is fully self-contained (subjects, refs, tester,
  run_tests.sh, Makefile) — copy it anywhere and `./run_tests.sh` works.
- **Style-agnostic grading** — harnesses test behaviour, not code shape:
  alternative idioms, helper functions or completely different algorithms all
  score, as long as they pass the tests.

## License

MIT — see [LICENSE](LICENSE).

---

<div align="center">

**Good luck with your exams!** 🍀

*Modeled after the exam ranks of [42exam.net](https://42exam.net) — built for practice,
not affiliated with the official 42 exam.*

</div>

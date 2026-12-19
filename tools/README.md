# tools/ – generators for the challenging_python & indepth_python suites

The two 42exam.net suites `Data/challenging_python` (Rank 05) and
`Data/indepth_python` (Rank 06) are generated **from data**:

| File | Purpose |
|---|---|
| `scrape_42exam.py` | Downloads the current subject definitions from `https://rank05.42exam.net/js/data.js` resp. `rank06.…` and writes them as `data/rankNN.json`. |
| `data/rank05.json`, `data/rank06.json` | Scraped snapshot (as of 2026-12): Rank 05 = 9 subjects, Rank 06 = 9 subjects. |
| `harness_extra.py` | Hand-maintained extra test cases per subject (built into the generated `harness.py`). |
| `gen_exams.py` | Generates the complete suites from the JSONs + `harness_extra.py`: `subjects/levelN/<name>/{assignment_en,assignment_de,type,candidate_file,harness.py}`, `tester/{exam.py,testlib.py}`, `run_tests.sh`, `Makefile`. Idempotent – safe to run repeatedly. |
| `error_report.py` | Compacts the append-only event logs (`state/analytics/*.md`) into the error reports `state/reports/c_exam_errors.md` + `python_errors.md`. Called by `start.sh` after every exam; manually: `make reports`. |

## Regeneration

```sh
# 1) (optional) refresh site data – only if the site changed:
python3 tools/scrape_42exam.py

# 2) regenerate the suites:
python3 tools/gen_exams.py

# 3) verify:
make verify
```

## Important / limitations

- **refs/ are NOT generated** – the 18 reference solutions
  (`Data/challenging_python/refs/`, `Data/indepth_python/refs/`) are
  hand-written and survive regeneration.
- **New subjects** (the site grows; e.g. a 9th Rank-05 subject
  `py_union_find_class` appeared in late 2026) produce a broken harness
  without maintenance. As soon as a new subject is scraped, register it in
  `gen_exams.py`: `FUNC_NAMES` (name variants), possibly `CLASS_BASED` /
  `TWO_FUNC` / `SORT_OUT`, extra test cases in `harness_extra.py` – plus a
  hand-written reference in `refs/`.
- Subjects with the site flag `unverified: true` (e.g. `py_union_find_class`,
  Rank 05) are assignments whose signature the site itself has not yet
  confirmed ("pending confirmation"). Harnesses test such subjects only
  against the invariants the site examples prove (for `py_union_find_class`:
  constructor-less call `UnionFind()`, `connected` → bool; the return value
  of `union` is deliberately left unchecked).
- `gen_exams.py` patches `Data/python_basic/tester/testlib.py` and
  `Data/python_medium/tester/testlib.py` (adds `run_examples_ns` and
  `sort_lists` to `check()`); the patch is idempotent (anchor checks).
- `Data/python_basic/tester/exam.py` is the **single source** for exam.py –
  `gen_exams.py` mirrors it to `python_medium` and copies it to
  `challenging_python`/`indepth_python`. Never edit the copies separately.

## Error reports & streak weighting (candidate analytics)

Every grading attempt of the five exams appends one line to an append-only
event log:

- C exam → `<repo>/state/analytics/c_events.md`
- all four Python exams → `<repo>/state/analytics/python_events.md`

Log lines (Markdown table): `time | suite | level | subject | result | reason`
(`time` = human-readable `YYYY-MM-DD HH:MM:SS`; legacy epoch numbers are
converted automatically at the next exam. `result ∈ ✅ PASS|❌ FAIL|⏰ TIMEOUT|
🏁 EXAM_END`; at exam end `reason` names the cause: `🛑 aborted` resp.
`⏰ time limit reached`, otherwise `score=…;done=…`). FAIL lines carry a
stable reason token emitted by the harnesses (a `[REASON] <token>` line:
`trailing-whitespace-only`, `missing-tail`, `extra-output`,
`value-mismatch`, `type-mismatch` (Python), `crash`, `exception`,
`timeout`; C harnesses may also emit `memory-mismatch`), joined with
` ; ` (max 3, deduped); the raw harness `[FAIL]` text is the fallback.
After every exam (resp.
timeout/abort), identical consecutive lines are compacted into one line with
an Nx counter: `reason` may then carry a counter, e.g.
`8x compile-error` (= 8× the same reason) resp. `8x` (8× correct, no reason).
The aggregator expands these counters again when evaluating – statistics and
the streak rule stay exact.

`tools/error_report.py` compacts these logs into two Markdown reports
(`state/reports/c_exam_errors.md`, `state/reports/python_errors.md`) –
called automatically after every exam (start.sh) resp. manually
via `make reports`. The more exams are taken, the richer the reports get;
reset = delete `state/analytics/*.md`. Legacy logs (`*.tsv`) are migrated
once automatically on first access.

**Streak rule:** `MATURE_STREAK = 10`, `MATURE_FACTOR = 0.1` – a subject
answered correctly 10× in a row without any wrong attempt receives only
0.1× selection weight at the next exam start (~10× less often). The same
values live in `tools/error_report.py`,
`Data/python_basic/tester/exam.py` (→ mirrored via `gen_exams.py`) and
`Data/c_exam/tester/exam.c`.

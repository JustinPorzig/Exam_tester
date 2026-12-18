# Study Sheets – learning material

These files are **learning material** and are **not** part of any grading.
They come 1:1 from the public repo
[Telal/Exam-42](https://codeberg.org/Telal/Exam-42)
(codeberg.org/Telal/Exam-42) and are reproduced here with attribution.

## Mapping: peer exam → our suite

| Our suite (`Data/…`) | Peer folder | Content |
|---|---|---|
| `python_basic` | `Exam-03` | `STUDYSHEET.md` (new built-ins) + `PYTHON_BUILTINS_INTERNALS.py` (re-implementations) |
| `python_medium` | `Exam-04` | same as above |
| `challenging_python` | `Exam-05` | same as above |
| `indepth_python` | `Exam-06` | same as above |

## Notes

- The `STUDYSHEET.md` files are **delta sheets**: each sheet describes only
  what is new compared to the previous exam — read them in the order
  03 → 04 → 05 → 06.
- The peer's `Exam-05` additionally contained a
  `py_room_scheduler_no_sort.py` variant (alternative writing style). We do
  **not** ship this variant as a subject — the harnesses accept any style
  anyway (see the main README, "Notes": grading is behaviour-based, not
  style-bound).
- `PYTHON_BUILTINS_INTERNALS.py` implements the relevant built-ins from
  scratch — for lookup and experimentation, not part of any exam.
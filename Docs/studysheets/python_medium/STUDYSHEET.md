# Python Exam-04 – New Built-ins & Methods Study Sheet

**This is a delta sheet.** It only covers what's **new in Exam-04** compared to
the existing Exam-03 sheet. Everything from Exam-03 still applies and is **not**
repeated here — see the main `STUDYSHEET.md` for that.

Exam-04 solutions: 7 files in `Level-1` … `Level-2`.

---

## New Built-in Functions

| Function | Description | Example |
|----------|-------------|---------|
| `any(iterable)` | `True` if at least one element is truthy (short-circuits) | `any(x > 3 for x in [1, 5, 2])` → `True` |
| `all(iterable)` | `True` if **all** elements are truthy (short-circuits on first falsy) | `all(x > 0 for x in [1, 5, 2])` → `True` |
| `min(iterable)` | Smallest element | `min([3, 1, 2])` → `1` |
| `min(iterable, key=fn)` | Smallest element by custom key | `min([3, 1, 2], key=lambda x: -x)` → `3` |
| `max(iterable)` | Largest element | `max([3, 1, 2])` → `3` |
| `sorted(iterable)` | **New list** with elements sorted (original unchanged) | `sorted([3, 1, 2])` → `[1, 2, 3]` |
| `list(iterable)` | Create a list from iterable (now actually used!) | `list(range(3))` → `[0, 1, 2]` |

> `list()` was listed in Exam-03 as "not used directly" — in Exam-04 it **is**
> used (`list(range(n + 1))` in `py_palindrome_partitioner`).

---

## New Dict Methods

| Method | Description | Example |
|--------|-------------|---------|
| `d.items()` | Iterate `(key, value)` pairs | `for k, v in d.items(): ...` |
| `d.values()` | Iterate only the values | `for v in d.values(): ...` |

> `d.keys()` is **not** used in Exam-04 (iterating `d` directly gives keys).

---

## New List Methods

| Method | Description | Example |
|--------|-------------|---------|
| `lst.sort()` | Sort **in-place** (returns `None`) | `lst = [3,1,2]; lst.sort()` → `lst == [1,2,3]` |

> **`.sort()` vs `sorted()`:** `.sort()` mutates, returns `None`.
> `sorted()` returns a new list. Used in `py_package_dependency_resolver`
> for deterministic output ordering.

---

## New Type: `set`

| Syntax | Description | Example |
|--------|-------------|---------|
| `{expr for x in it if cond}` | Set comprehension — deduplicates, unordered | `{c for c in "aab"}` → `{'a','b'}` |
| `x in s` (set) | Membership test, **O(1)** average | `(0,0) in star_set` |

> Sets deduplicate automatically and have O(1) lookup (via hashing).
> Used in `py_constellation_mapper` for star coordinates.

---

## New Expressions & Syntax

| Syntax | Description | Example |
|--------|-------------|---------|
| `lambda args: expr` | Anonymous inline function | `lambda i: active[i][idx[i]]` |
| `fn(..., key=lambda ...)` | Sort/min/max by custom key | `min(cands, key=lambda i: arr[i])` |
| `{k: v for k in it}` | Dict comprehension | `{p: 0 for p in packages}` |
| `{expr for x in it}` | Set comprehension | `{(r, c) for r, c in stars}` |
| `[x] * n` | List repetition | `[0] * 3` → `[0, 0, 0]` |

---

## ⚠️ Important: `sorted()` / `.sort()` are NOT always forbidden

This trips people up. The status depends **entirely on the assignment**:

| File | `sorted` / `.sort` status | Why |
|------|---------------------------|-----|
| `py_cryptic_sorter` (Exam-03) | **FORBIDDEN** | Assignment says `"Forbidden functions: sorted(), list.sort()"` |
| `py_package_dependency_resolver` (Exam-04) | **ALLOWED** | Assignment says nothing about it |

**Rule:** Only banned if the assignment explicitly says so.
When in doubt, read the assignment — do **not** assume global bans.

---

## Quick Reference – What Each Exam-04 Solution Uses (new stuff only)

| File | New built-ins / methods / syntax |
|------|-----------------------------------|
| `py_array_rotation_detector.py` | `any()` + generator |
| `py_constellation_mapper.py` | Set comprehension, `set` lookup (`in`), generator in `"".join` |
| `py_list_intersection_finder.py` | `any()` + generator, `all()` + generator |
| `py_merge_sorted_lists.py` | `min(..., key=lambda ...)`, `sum()` + generator, `[0] * n`, `list[int]` |
| `py_package_dependency_resolver.py` | `sorted()`, `lst.sort()`, `d.items()`, `d.values()`, dict comprehension, `lambda` (implicit via sort) |
| `py_palindrome_partitioner.py` | `min()`, `list(range(...))` |
| `py_sliding_window_maximum.py` | `max()` + list comprehension with slice |

---

## Updated Rules of Thumb (for Exam-04)

All Exam-03 rules still apply. New ones:

8. **`sorted()` / `.sort()` are conditionally allowed** — only forbidden if the
   assignment says so explicitly. Check the assignment before assuming.
9. **`any()` / `all()` replace explicit "found" / "every" flags** — they short-circuit
   and read like the problem statement ("if any element…", "if all elements…").
10. **Set comprehensions dedupe + give O(1) lookup** — use them when you need
    "unique elements" or "fast membership test on coordinates/values".
11. **`min(..., key=fn)` beats a manual loop** for "find smallest by criterion" —
    it short-circuits nothing but is idiomatic and less error-prone.

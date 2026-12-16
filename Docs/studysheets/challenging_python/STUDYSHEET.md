# Python Exam-05 – New Built-ins & Methods Study Sheet

**This is a delta sheet.** It only covers what's **new in Exam-05** compared to
the Exam-03 and Exam-04 sheets. Everything from those sheets still applies and
is **not** repeated here — read all three together for the full picture.

Exam-05 solutions: 9 files in `Level-1` … `Level-3`.

---

## New Built-in Functions

| Function | Description | Example |
|----------|-------------|---------|
| `divmod(a, b)` | Returns `(a // b, a % b)` as a tuple — floor-div and remainder in one call | `divmod(13, 9)` → `(1, 4)` |
| `enumerate(iterable)` | Yields `(index, element)` pairs | `for i, c in enumerate("abc"): ...` → `(0,'a'), (1,'b'), (2,'c')` |

> **`sorted()` with `key=`** — `sorted()` was introduced in Exam-04, `key=` on
> `min()`/`max()` too — but **`sorted(iterable, key=fn)`** as a combination is
> new in Exam-05 (`py_room_scheduler`). Same for tuple-form `sorted(meetings,
> key=lambda m: m[0])`.

---

## New String ↔ Int Conversions

| Syntax | Description | Example |
|--------|-------------|---------|
| `int(char)` | Single-char digit → int (alternative to `ord(c) - ord("0")`) | `int("5")` → `5` |
| `str(number)` | Int → string | `str(42)` → `"42"` |
| `s * n` (string repetition) | Repeat a string n times | `"ab" * 3` → `"ababab"` |
| `ch * count` | Build repeated chars directly (used in decompress) | `'a' * 5` → `"aaaaa"` |

> **Prefer `int(c)` over `ord(c) - ord('0')`** — shorter, same result, both
> are built-ins. `int("5")` works because `int()` parses digit strings.
> Guard with `"0" <= c <= "9"` first to avoid `ValueError` on non-digits.

---

## New: `for … else`

| Syntax | Description |
|--------|-------------|
| `for x in it: ... else: ...` | `else` block runs **only if the loop completed without `break`** |

```python
for room_id in range(len(last_end)):
    if last_end[room_id] <= start:
        ...
        break
else:
    # no break -> no free room found
    last_end.append(end)
```

> **Not to be confused with `if/else`.** The `else` belongs to the `for`, and
> fires only when no `break` was hit. Perfect for "search, and if not found, do X".
> Replaces the classic `found = False; ...; if not found: ...` pattern.

---

## New: `typing` module (conditionally allowed)

| Syntax | Description |
|--------|-------------|
| `from typing import Any` | Import `Any` for type hints |
| `dict[str, Any]` | Dict with string keys and arbitrary values |

> **Important:** `"Allowed functions: import typing"` appeared in an
> Exam-05 assignment (`py_island_matrix_counter`). This means the **`typing`
> module is explicitly allowed when stated**, unlike most imports.
> **Always check the assignment** — `import typing` is not globally allowed.

> Use `Any` when the value type is heterogeneous (e.g. a dict with `int` and
> `dict` values, like `room_assignments`).

---

## New Patterns (not built-ins, but recurring idioms)

### Direction tuples (grid traversal)

```python
for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    nr, nc = r + dr, c + dc
    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
        ...
```

- Replaces 4 duplicated `if` blocks (up/down/left/right) with **one loop**.
- Add `(1,1), (-1,-1), (1,-1), (-1,1)` for 8 directions.
- Works for BFS/DFS, flood fill, pattern search.

### `parts + "".join(parts)` idiom

```python
parts: list[str] = []
for ...:
    parts.append(...)
return "".join(parts)
```

- **O(n)** overall vs **O(n²)** for `result += ...` in a loop.
- Used in `compress`, `decompress`, `py_nebular_compressor`.

### Bool-as-int in `sum`

```python
diff = sum(a != b for a, b in zip(current, word))
```

- `a != b` is `True`/`False` → counted as `1`/`0` by `sum()`.
- Shorter than counting in an explicit loop.
- **Trade-off:** loses early-exit (`break` when `diff > 1`). Fine for short strings.

---

## New Set Methods

| Method | Description | Example |
|--------|-------------|---------|
| `s.add(x)` | Add element to a set (no-op if already present) | `visited.add("word")` |
| `{x}` (set literal) | Set with initial elements | `visited: set[str] = {start}` |

> Set **literals** `{x, y}` are new (Exam-04 only had set *comprehensions*
> `{expr for x in it}`). Both build a `set`.

---

## Quick Reference – What Each Exam-05 Solution Uses (new stuff only)

| File | New built-ins / methods / syntax |
|------|-----------------------------------|
| `py_compress_decompress.py` | `str(int)`, `int(char)`, `ch * count` (str repetition), `"".join` |
| `py_graph_cycle_detector.py` | `any()` + generator with filter, `dict.get` with `0` default |
| `py_nebular_compressor.py` | `divmod()`, `int(char)`, `(ch + "9") * full`, `ch * count`, `action not in (...)` |
| `py_room_scheduler.py` | `sorted(..., key=lambda)`, `for...else`, `from typing import Any`, tuple unpacking |
| `py_room_scheduler_no_sort.py` | Manual insertion sort + `for...else` (backup version) |
| `py_island_matrix_counter.py` | Direction-tuples loop, chained comparison `0 <= nr < rows`, `while stack:` |
| `py_prism_detector.py` | `enumerate(pattern)`, ragged-row bounds via `len(grid[nr])` |
| `py_spiral_matrix.py` | `[[0] * n for _ in range(n)]`, `range(..., -1)` reverse iter |
| `py_word_ladder.py` | `sum(a != b for ...)` with `zip`, `set` literal `{start}`, `visited.add()` |

---

## Updated Rules of Thumb (for Exam-05)

All Exam-03 + Exam-04 rules still apply. New ones:

12. **`divmod(a, b)` beats `a // b` + `a % b`** when you need both — one call,
    clear intent, and it's a standard idiom.
13. **`enumerate()` beats `range(len(seq))`** when you need index + element —
    no `seq[i]` lookups, more readable.
14. **`for...else` for "search or default"** — replaces the `found = False` flag.
    Remember: `else` fires when **no** `break` happened.
15. **`int(char)` beats `ord(char) - ord("0")`** for single-digit parsing —
    shorter, same result, still a built-in.
16. **`s * n` (string repetition)** for building repeated strings —
    `'a' * 5` is O(n) and idiomatic, beats a `for`-loop with `+=`.
17. **`sorted(iterable, key=fn)` is conditionally allowed** — same status as
    `sorted()` itself: check the assignment. Exam-04's `py_cryptic_sorter`
    forbids it; Exam-05's `py_room_scheduler` doesn't.
18. **`from typing import Any` is allowed only if the assignment says
    `"Allowed functions: import typing"`** — not globally available.
19. **Direction tuples for grid traversal** — a list `[(dr, dc, ...)]` +
    one inner loop beats 4/8 duplicated `if` blocks.

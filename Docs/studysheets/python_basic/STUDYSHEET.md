# Python Exam-03 – Built-ins & Methods Study Sheet

Overview of all built-in functions, methods and syntax used in the 14 Exam-03 solutions.

`"Allowed functions: None"` in the C template means **no imports** for Python.
Built-ins like `len()`, `ord()`, `chr()`, `zip()`, `range()` are part of the language
and are **hopefully allowed** (but I'm not 100% sure yet) unless the assignment explicitly forbids them.

> [!CAUTION]
> Should built-in functions unexpectedly not be permitted, please refer to **"PYTHON_BUILTINS_INTERNALS"**, where you will find reimplementations of all the built-ins used.

---

## Built-in Functions

| Function | Description | Example |
|----------|-------------|---------|
| `len(obj)` | Number of elements in a string/list/tuple/dict | `len("abc")` → `3` |
| `range(stop)` / `range(start, stop)` | Iterable of integers (stop exclusive) | `range(3)` → `0,1,2` |
| `ord(ch)` | Unicode code point of a single character | `ord('A')` → `65` |
| `chr(n)` | Character for a Unicode code point | `chr(65)` → `'A'` |
| `zip(a, b)` | Pairs elements from two iterables (stops at shortest) | `zip("ab", "xy")` → `('a','x'), ('b','y')` |
| `sum(iterable)` | Sum of all elements | `sum([1,2,3])` → `6` |
| `next(iterator, default)` | Next element, or `default` if exhausted | `next((i for i in range(5) if i > 2), -1)` → `3` |
| `list(iterable)` | Create a list (not used directly, but `[]` is) | — |
| `dict()` | Create a dict (not used directly, but `{}` is) | — |
| `str(obj)` | Convert to string (not used directly) | — |
| `int(obj)` | Convert to integer (not used directly) | — |
| `bool(obj)` | Convert to boolean (not used directly) | — |

---

## String Methods

| Method | Description | Example |
|--------|-------------|---------|
| `s.lower()` | Copy with all letters lowercase | `"AbC".lower()` → `"abc"` |
| `s.upper()` | Copy with all letters uppercase | `"AbC".upper()` → `"ABC"` |
| `s.find(sub)` | Index of first occurrence, `-1` if not found | `"abc".find('b')` → `1` |
| `s.find(sub, start)` | Like `find`, but search starts at `start` | `"abcabc".find('a', 1)` → `3` |
| `"".join(iterable)` | Concatenate iterable into a single string | `"".join(['a','b'])` → `"ab"` |
| `s.isalpha()` | `True` if all chars are alphabetic (Unicode-aware) | `"abc".isalpha()` → `True` |
| `s.isupper()` | `True` if all cased chars are uppercase | `"AB".isupper()` → `True` |

> **Note:** `.isalpha()` and `.isupper()` are Unicode-aware. For strict ASCII
> behaviour (like the C exams), use `('a' <= ch <= 'z') or ('A' <= ch <= 'Z')`
> instead — that's what **all** Exam-03 solutions do. The methods are listed here
> for reference only.

---

## List Methods

| Method | Description | Example |
|--------|-------------|---------|
| `lst.append(x)` | Add `x` to the end (in-place) | `[1,2].append(3)` → `[1,2,3]` |
| `lst.insert(i, x)` | Insert `x` at index `i` (in-place) | `[1,3].insert(1, 2)` → `[1,2,3]` |
| `lst.pop()` | Remove and return the last element | `[1,2,3].pop()` → `3` (list: `[1,2]`) |
| `lst.extend(iterable)` | Append all elements from iterable | `[1,2].extend([3,4])` → `[1,2,3,4]` |

---

## Dict Methods

| Method | Description | Example |
|--------|-------------|---------|
| `d.get(key, default)` | Value for `key`, or `default` if missing | `{'a':1}.get('b', 0)` → `0` |
| `d[key]` | Direct access / assignment | `d['x'] = 5` |

> `d.get(key, default)` is used in `py_anagram` and `py_string_permutation_checker`
> to combine "does the key exist?" and "read its value" into one expression.

---

## Slicing & Comprehensions

| Syntax | Description | Example |
|--------|-------------|---------|
| `s[start:stop]` | Substring / sublist (stop exclusive) | `"abcde"[1:3]` → `"bc"` |
| `s[start:]` / `s[:stop]` | From `start` to end / start to `stop` | `"abcde"[2:]` → `"cde"` |
| `s[::-1]` | Reversed copy (step `-1`) | `"abc"[::-1]` → `"cba"` |
| `[expr for x in iterable]` | List comprehension | `[c.upper() for c in "ab"]` → `['A','B']` |
| `(expr for x in iterable)` | Generator expression (lazy) | `sum(1 for c in "abc")` → `3` |
| `[expr for x in it if cond]` | Filtered comprehension | `[c for c in "a1b" if c.isalpha()]` → `['a','b']` |

---

## Expressions & Operators

| Syntax | Description | Example |
|--------|-------------|---------|
| `a if cond else b` | Ternary (conditional expression) | `'A' if x > 0 else 'B'` |
| `i = j = 0` | Chain assignment (both get `0`) | `i, j` → `0, 0` |
| `x in s` | Membership test (string/list/dict) | `'a' in "abc"` → `True` |
| `x not in s` | Negated membership | `'z' not in "abc"` → `True` |
| `a <= b <= c` | Chained comparison | `2 <= 5 <= 10` → `True` |
| `and`, `or`, `not` | Logical operators (short-circuit) | `True and False` → `False` |
| `not container` | Truthiness: empty list/str/dict is falsy | `not ""` → `True` |

---

## Keywords

| Keyword | Description |
|---------|-------------|
| `if` / `elif` / `else` | Conditional branching |
| `for x in iterable` | Loop over iterable |
| `while cond` | Loop while condition is true |
| `return value` | Return from function |
| `def name(params) -> type` | Function definition with type hints |

---

## Type Annotations (used in signatures)

| Annotation | Meaning |
|------------|---------|
| `str` | String |
| `int` | Integer |
| `bool` | Boolean |
| `list[int]` | List of integers |
| `list[str]` | List of strings |
| `list[list[int]]` | 2D list (matrix) |
| `dict[str, int]` | Dict mapping string → int |

---

## Forbidden in Exam-03 (explicitly)

| Function / Method | Where forbidden | Workaround used |
|-------------------|-----------------|-----------------|
| `sorted(iterable)` | `py_cryptic_sorter` | Manual insertion sort |
| `list.sort()` | `py_cryptic_sorter` | Manual insertion sort |

> When an assignment says `"Forbidden functions: …"`, **only** those are banned.
> If it says nothing, built-ins are fair game — but always read the assignment.

---

## Quick Reference – What Each Solution Uses

| File | Key Built-ins / Methods / Syntax |
|------|-----------------------------------|
| `py_bracket_validator.py` | `list[str]`, `dict` literal, `in` (str), `list.append`, `list.pop`, `not`, `d[k]` |
| `py_cryptic_sorter.py` | `list[str]`, `len`, `zip`, `sum` + generator, `next(gen, default)`, `range`, `.lower()`, ternary, `list.insert` |
| `py_echo_validator.py` | `"".join` + generator, `.lower()`, `not`, `[::-1]`, chained comparison |
| `py_mirror_matrix.py` | `list[list[int]]`, list comprehension, `[::-1]` |
| `hidenp.py` | `str.find(sub, start)` |
| `py_inter.py` | `in`, `not in`, `and`, `+=` (str) |
| `py_number_base_converter.py` | `not`, `and`, `or`, `.upper()`, `.find()`, `%`, `//=`, `while value` (truthiness) |
| `py_pattern_tracker.py` | `.find()`, `and`, `!=`, `==` |
| `py_anagram.py` | `"".join` + generator, `.lower()`, `len`, `dict[str, int]`, `d.get(k, 0)`, `d[k] += / -=` |
| `py_shadow_merge.py` | `list[int]`, `i = j = 0`, `len`, `while`, `list.append`, `list.extend`, slicing |
| `py_string_permutation_checker.py` | `len`, `dict[str, int]`, `d.get(k, 0)`, `d[k] += / -=` |
| `py_string_sculptor.py` | `list[str]`, chained comparison, `or`, ternary, `.lower()`, `.upper()`, `%`, `list.append`, `"".join` |
| `py_twist_sequence.py` | `len`, `%`, slicing `[n-k:]` / `[:n-k]`, `+` (list concat) |
| `py_whisper_cipher.py` | `ord`, `chr`, `%`, chained comparison, `or`, ternary, `+=` (str) |

---

## Rules of Thumb

1. **No imports** – `import math`, `import re`, etc. are not allowed.
2. **`for` loops are fine** – unlike the C exams, Python `for` is idiomatic.
3. **`len()` is almost always allowed** – it's a built-in, not a "forbidden function".
4. **Read the assignment** – if it says `"Forbidden functions"`, obey; otherwise built-ins are safe.
5. **Return types matter** – `bool`, `int`, `str`, `list` must match the signature exactly.
6. **Prefer ASCII checks over `.isalpha()` / `.isupper()`** – consistent with the C exams and avoids Unicode surprises.
7. **Use `"".join(...)` over `+=` in loops** – O(n) vs O(n²) string concatenation.

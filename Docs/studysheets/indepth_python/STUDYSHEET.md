# Python Exam-06 – New Built-ins & Methods Study Sheet

**This is a delta sheet.** It only covers what's **new in Exam-06** compared to
the Exam-03, Exam-04, and Exam-05 sheets. Everything from those sheets still
applies and is **not** repeated here — read all four together for the full picture.

Exam-06 solutions: 9 files in `Level-1` … `Level-2`. This exam introduces
**class-based data structures** (Trie, DSU, Heap, LRU cache) — the first time
custom classes with multiple methods are the focus.

---

## New Built-in Functions

| Function | Description | Example |
|----------|-------------|---------|
| `iter(iterable)` | Returns an iterator over the iterable | `iter([1, 2, 3])` → iterator object |
| `next(iterator)` | Next element (no default → `StopIteration` on empty) | `next(iter([1, 2]))` → `1` |
| `min(a, b)` | Smaller of **two** values (2-arg form) | `min(3, 5)` → `3` |
| `max(a, b)` | Larger of **two** values (2-arg form) | `max(3, 5)` → `5` |

> **`next()` without default** is new — Exam-03's `py_cryptic_sorter` used
> `next((...), default)`. Here `next(iter(x))` is called without a default
> (safe because the container is guaranteed non-empty).

> **`min(a, b)` / `max(a, b)`** — Exam-04 only used `min(iterable, key=...)`.
> The 2-argument form is new (used in `bridge_finder` to build sorted tuples:
> `(min(u, parent), max(u, parent))`).

---

## New Dict Methods

| Method | Description | Example |
|--------|-------------|---------|
| `d.pop(key)` | Remove `key` and **return its value** (raises `KeyError` if missing) | `d = {'a': 1}; d.pop('a')` → `1`, `d == {}` |

> **Important:** `dict.pop(key)` returns the removed **value**. In `CacheKeeper`,
> `value = self.cache.pop(key)` both deletes and retrieves in one call — then
> `self.cache[key] = value` re-inserts it at the end (MRU). This is the **core
> trick** of the LRU cache without `OrderedDict`.

> Note: `dict.popitem()` removes the **last** (most recent) key, not the first.
> For LRU we need the **first** (oldest) key → `next(iter(dict))`, not `popitem()`.

---

## New List Methods

| Method | Description | Example |
|--------|-------------|---------|
| `lst.remove(x)` | Remove first occurrence of `x` (by **value**, not index) | `[1, 2, 3].remove(2)` → `[1, 3]` |

> Raises `ValueError` if not present. Used in `task_order` to pull the
> smallest available index out of the `available` list.

---

## New Operators & Syntax

| Syntax | Description | Example |
|--------|-------------|---------|
| `set1 \| set2` | **Set union** — all elements from both sets | `{1, 2} \| {2, 3}` → `{1, 2, 3}` |
| `a = b = value` | **Chained assignment** — both get the value | `disc[v] = low[v] = timer` |
| `int \| None` | **Union type** (Python 3.10+ type hint) | `def peek(self) -> int \| None:` |
| `{v for ns in data for v in ns}` | **Nested set comprehension** (2D flatten) | `{v for ns in [[1,2],[2,3]] for v in ns}` → `{1,2,3}` |

> **Set union `\|`** — new. In Exam-04/05 we had set comprehensions and `in`.
> `set1 | set2` combines them. Used in `bridge_finder` to collect all nodes
> from `set(graph)` (keys) and all neighbor values.

> **Chained assignment** — `disc[v] = low[v] = timer` sets **both** to the same
> value (in left-to-right order, but they're independent targets). Same as two
> assignments, one line.

> **`int | None`** is syntactic sugar for `Union[int, None]` — valid from
> Python 3.10 onward. On older Python (< 3.10) you'd need
> `from typing import Optional` and `Optional[int]`. 42 exam machines are
> typically 3.10+.

---

## New Patterns (recurring idioms)

### `next(iter(dict))` — first key in O(1)

```python
oldest = next(iter(self.cache))   # first key = least recently used
self.cache.pop(oldest)            # evict it
```

- `iter(dict)` yields keys in **insertion order** (guaranteed since Python 3.7).
- `next(...)` gives the first one — O(1).
- Replaces the classic `for k in dict: break` pattern (shorter, cleaner).
- **Dict insertion order = LRU order:** `pop(key)` + reinsert moves a key to the
  end (MRU). Eviction takes from the front (LRU).

### `sorted(dict)` — sorted keys

```python
for ch in sorted(current.children):   # iterates keys alphabetically
    collect(current.children[ch], path + ch)
```

- `sorted(d)` returns a **list of the dict's keys**, sorted.
- Same as `sorted(d.keys())` — no need to write `.keys()` explicitly.
- Used in `trie_autocomplete` to walk the Trie in lexicographic order without
  a final `sorted(results)` call.

### Class-based data structures

Exam-06 introduces full classes with multiple methods:

- **Trie** (`_TrieNode` + `PrefixDictionary` / `trie_autocomplete`)
- **Union-Find** (`UnionFind` with `find` / `union` / `connected`)
- **Min-Heap** (`MinHeap` with `push` / `pop` / `peek` / `size`)
- **LRU Cache** (`CacheKeeper` with `get` / `put`)

These are not new built-ins — the algorithms themselves (Tarjan's bridges,
Kahn's topological sort, path compression, sift up/down) are the challenge.
But it's the first exam where **custom class methods with state** are central.

---

## Quick Reference – What Each Exam-06 Solution Uses (new stuff only)

| File | New built-ins / methods / syntax |
|------|-----------------------------------|
| `pack_strings.py` | `int(char)` (already known), `"".join(genexpr)` (already known), string slicing |
| `prefix_dictionary.py` | Class-based (`_TrieNode` with `children: dict`, `is_end: bool`), `starts_with("")` special case |
| `redundant_link.py` | Union-Find with **path halving** (`parent[x] = parent[parent[x]]`), `list(range(n+1))` |
| `task_order.py` | `list.remove(x)`, `min(available)` + `remove` for tie-break, `[[] for _ in range(n)]` (not `[[]]*n`!) |
| `trie_autocomplete.py` | `sorted(dict)` → sorted keys, Trie DFS with sorted children |
| `bridge_finder.py` | `set \| set` (union), nested set comprehension `{v for ns in ... for v in ns}`, `min(a,b)`/`max(a,b)`, chained assign `disc[v] = low[v] = timer`, `v in disc` |
| `cache_keeper.py` | `dict.pop(key)` (returns value), `next(iter(dict))` for first key, dict insertion order as LRU |
| `min_heap.py` | `int \| None` union type, tuple-swap `(a, b) = (b, a)` |
| `union_find_system.py` | `list(range(n))`, `[0] * n`, union-by-rank swap trick `rx, ry = ry, rx` |

---

## Updated Rules of Thumb (for Exam-06)

All Exam-03 + 04 + 05 rules still apply. New ones:

20. **`dict.pop(key)` returns the removed value** — use it when you need
    "remove and get value" in one step (LRU refresh, cache eviction).
21. **`next(iter(dict))` is the O(1) way to get the first key** — relies on
    Python 3.7+ insertion order. Do **not** use `popitem()` for LRU — it pops
    the *last* (MRU) key.
22. **Dict insertion order = LRU order** — `pop(key)` + `dict[key] = value`
    moves a key to the end (MRU). Evict from the front (LRU). This is how to
    implement an O(1) LRU cache without `OrderedDict`.
23. **`set1 | set2` combines two sets** — shorter than `set1.union(set2)`.
    Common when gathering nodes from multiple sources (keys + values).
24. **`min(a, b)` / `max(a, b)`** with 2 args beat manual swaps for ordering
    a tuple — `(min(u, v), max(u, v))` guarantees `first < second`.
25. **`int | None`** (Python 3.10+) replaces `Optional[int]` — no `typing` import
    needed. On older Python fall back to `from typing import Optional`.
26. **`sorted(dict)` sorts the keys** — no need for `sorted(d.keys())`. Useful
    for lexicographic DFS through a Trie or any dict-based structure.
27. **`[[] for _ in range(n)]`, NOT `[[]] * n`** — the comprehension creates
    n **independent** empty lists; `[[]] * n` makes n references to the **same**
    list (mutation of one affects all). Classic bug in adjacency-list setups.
28. **Chained assignment `a = b = value`** sets both targets — useful for
    initializing `disc[v] = low[v] = timer` in one go.
29. **Nested set comprehension `{v for ns in data for v in ns}`** flattens
    2D data into a deduplicated set — useful for gathering graph neighbors.

# =============================================================================
# PYTHON BUILT-INS – REIMPLEMENTATIONS (Exam-05 additions)
# =============================================================================
# Delta file: only the built-ins, methods, and syntax NEW in Exam-05 relative
# to Exam-03/04. Covers:
#   divmod(), enumerate(), int(str), str(int), s * n (string repetition),
#   sorted(..., key=), set.add() + `in` on sets, and the for...else pattern.
#
# Already covered elsewhere (do NOT reimplement here):
#   - len, range, ord, chr, zip, sum, next   -> Exam-03 internals file
#   - any, all, min, max, sorted (no key),   -> Exam-04 internals file
#     list, set (dedup), dict.items/values
#
# Educational versions — not for exam use. Real implementations are faster.
# =============================================================================


# -----------------------------------------------------------------------------
# my_divmod() – quotient AND remainder in one call
# -----------------------------------------------------------------------------
# Returns (a // b, a % b) as a tuple. The "definition" version uses // and %
# directly (O(1) on CPython small ints). A manual long-division version would
# be O(a/b) — see my_divmod_manual() below for the educational algorithm.
# -----------------------------------------------------------------------------

def my_divmod(a, b):
    if b == 0:
        raise ZeroDivisionError("integer division or modulo by zero")
    return (a // b, a % b)


# -----------------------------------------------------------------------------
# my_divmod_manual() – repeated subtraction (positive ints only)
# -----------------------------------------------------------------------------
# Shows HOW quotient and remainder are computed: keep subtracting b until
# the remainder is smaller than b. O(a/b) — terrible for big numbers.
# Real divmod uses machine-level division (a single CPU instruction).
# NOTE: restricted to a >= 0, b > 0 (negative-sign handling is its own topic).
# -----------------------------------------------------------------------------

def my_divmod_manual(a, b):
    if b == 0:
        raise ZeroDivisionError("integer division or modulo by zero")
    if a < 0 or b < 0:
        raise ValueError("my_divmod_manual only supports a >= 0 and b > 0")
    quotient = 0
    remainder = a
    while remainder >= b:
        remainder -= b
        quotient += 1
    return (quotient, remainder)


# -----------------------------------------------------------------------------
# my_enumerate() – (index, element) pairs
# -----------------------------------------------------------------------------
# Real enumerate() returns a lazy iterator. This version builds a list, which
# is fine for learning. `start` controls the first index.
# -----------------------------------------------------------------------------

def my_enumerate(iterable, start=0):
    result = []
    index = start
    for element in iterable:
        result.append((index, element))
        index += 1
    return result


# -----------------------------------------------------------------------------
# my_int() – string of digits → integer
# -----------------------------------------------------------------------------
# Focused on the Exam-05 use case: parsing ASCII-digit strings like "5" or
# "-42". Real int() also accepts base prefixes (0x, 0o), whitespace, signs,
# underscores, and non-ASCII digits (e.g. "١٢٣") — out of scope here.
# -----------------------------------------------------------------------------

def my_int(s):
    if not s:
        raise ValueError("invalid literal for int() with base 10: ''")
    negative = False
    i = 0
    if s[0] == "-":
        negative = True
        i = 1
    elif s[0] == "+":
        i = 1
    if i >= len(s):
        raise ValueError(f"invalid literal for int(): {s!r}")
    value = 0
    while i < len(s):
        ch = s[i]
        if not ("0" <= ch <= "9"):
            raise ValueError(f"invalid literal for int(): {s!r}")
        value = value * 10 + (ord(ch) - ord("0"))
        i += 1
    return -value if negative else value


# -----------------------------------------------------------------------------
# my_str() – integer → string (a.k.a. itoa)
# -----------------------------------------------------------------------------
# 0 is a special case: the divmod loop would produce an empty string.
# Handles negative numbers by prepending '-' at the end.
# -----------------------------------------------------------------------------

def my_str(n):
    if n == 0:
        return "0"
    negative = n < 0
    if negative:
        n = -n
    digits = "0123456789"
    parts = []
    while n > 0:
        n, rem = my_divmod(n, 10) if False else (n // 10, n % 10)
        parts.append(digits[rem])
    if negative:
        parts.append("-")
    return "".join(reversed(parts))


# -----------------------------------------------------------------------------
# my_repeat() – string repetition ("ab" * 3 == "ababab")
# -----------------------------------------------------------------------------
# Real s * n is O(len(s) * n) with a fast C-level memcpy. This version
# appends in a Python loop — same result, slower. Handles n <= 0 → "".
# -----------------------------------------------------------------------------

def my_repeat(s, n):
    if n <= 0:
        return ""
    parts = []
    for _ in range(n):
        parts.append(s)
    return "".join(parts)


# -----------------------------------------------------------------------------
# MySet – simplified set with .add() and `in`
# -----------------------------------------------------------------------------
# Real set uses a hash table: O(1) average add/contains, unordered, dedup.
# Without hashing this is a deduplicated list: same SEMANTICS, but O(n) add
# and O(n) `in` — and iteration order is "first insertion" (a bonus).
# -----------------------------------------------------------------------------

class MySet:
    def __init__(self):
        self._items = []

    def _index_of(self, x):
        i = 0
        while i < len(self._items):
            if self._items[i] == x:
                return i
            i += 1
        return -1

    def add(self, x):
        if self._index_of(x) == -1:
            self._items.append(x)

    def __contains__(self, x):
        return self._index_of(x) != -1

    def __len__(self):
        return len(self._items)

    def __iter__(self):
        for x in self._items:
            yield x

    def __repr__(self):
        return "MySet(" + repr(self._items) + ")"


# -----------------------------------------------------------------------------
# my_sorted() – sorted copy, WITH optional key= (extends the Exam-04 version)
# -----------------------------------------------------------------------------
# Exam-04's my_sorted had no key= parameter. Here we add it: sorted by
# key(x) if given, else by x itself. Insertion sort (stable, O(n^2)).
# Real sorted(key=) uses Timsort (O(n log n)) and calls key exactly once
# per element (pre-computed) — this version calls key() inside the loop,
# which is simpler to read but slightly slower.
# -----------------------------------------------------------------------------

def my_sorted(iterable, key=None):
    lst = []
    for x in iterable:
        lst.append(x)
    n = len(lst)
    i = 1
    while i < n:
        current = lst[i]
        current_key = key(current) if key else current
        j = i - 1
        while j >= 0:
            prev_key = key(lst[j]) if key else lst[j]
            if prev_key > current_key:
                lst[j + 1] = lst[j]
                j -= 1
            else:
                break
        lst[j + 1] = current
        i += 1
    return lst


# -----------------------------------------------------------------------------
# for...else – NOT a built-in, but new in Exam-05
# -----------------------------------------------------------------------------
# The `else` block runs ONLY when the loop ended without `break`.
# Classic pattern: "search, and if not found, do the default".
# Two equivalent functions below — the second is shorter and idiomatic.
# -----------------------------------------------------------------------------

def find_room_with_flag(last_end, start, new_end):
    found = False
    room_id = 0
    while room_id < len(last_end):
        if last_end[room_id] <= start:
            last_end[room_id] = new_end
            found = True
            break
        room_id += 1
    if not found:
        last_end.append(new_end)
    return last_end


def find_room_with_else(last_end, start, new_end):
    for room_id in range(len(last_end)):
        if last_end[room_id] <= start:
            last_end[room_id] = new_end
            break
    else:
        last_end.append(new_end)
    return last_end


# -----------------------------------------------------------------------------
# NOT REIMPLEMENTED
# -----------------------------------------------------------------------------
# from typing import Any
#   - This is a MODULE import, not a built-in. Cannot be reimplemented;
#     it's either available (assignment says "import typing" is allowed)
#     or not. `Any` just tells mypy "any type is fine here".
# -----------------------------------------------------------------------------


# -----------------------------------------------------------------------------
# SELF-TEST
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    # my_divmod
    assert my_divmod(13, 9) == (1, 4)
    assert my_divmod(9, 9) == (1, 0)
    assert my_divmod(0, 5) == (0, 0)
    try:
        my_divmod(1, 0)
        assert False, "expected ZeroDivisionError"
    except ZeroDivisionError:
        pass

    # my_divmod_manual (same results as divmod for positive ints)
    assert my_divmod_manual(13, 9) == (1, 4)
    assert my_divmod_manual(0, 5) == (0, 0)
    assert my_divmod_manual(100, 7) == (14, 2)

    # my_enumerate
    assert my_enumerate("abc") == [(0, 'a'), (1, 'b'), (2, 'c')]
    assert my_enumerate("ab", start=5) == [(5, 'a'), (6, 'b')]
    assert my_enumerate([]) == []
    assert my_enumerate([10, 20]) == [(0, 10), (1, 20)]

    # my_int
    assert my_int("0") == 0
    assert my_int("5") == 5
    assert my_int("42") == 42
    assert my_int("-42") == -42
    assert my_int("+7") == 7
    try:
        my_int("")
        assert False, "expected ValueError"
    except ValueError:
        pass
    try:
        my_int("abc")
        assert False, "expected ValueError"
    except ValueError:
        pass

    # my_str
    assert my_str(0) == "0"
    assert my_str(5) == "5"
    assert my_str(42) == "42"
    assert my_str(-42) == "-42"
    assert my_str(1234567890) == "1234567890"

    # my_repeat
    assert my_repeat("ab", 3) == "ababab"
    assert my_repeat("a", 5) == "aaaaa"
    assert my_repeat("x", 1) == "x"
    assert my_repeat("x", 0) == ""
    assert my_repeat("x", -2) == ""

    # MySet
    s = MySet()
    assert len(s) == 0
    s.add("a")
    s.add("b")
    s.add("a")          # duplicate -> ignored
    assert len(s) == 2
    assert "a" in s
    assert "c" not in s
    assert list(s) == ["a", "b"]

    # my_sorted (no key)
    assert my_sorted([3, 1, 2]) == [1, 2, 3]
    assert my_sorted([]) == []
    assert my_sorted((5, 2, 8)) == [2, 5, 8]

    # my_sorted (with key)
    meetings = [[0, 30], [5, 10], [15, 20]]
    sorted_m = my_sorted(meetings, key=lambda m: m[0])
    assert sorted_m == [[0, 30], [5, 10], [15, 20]]

    meetings2 = [[5, 10], [0, 30], [15, 20]]
    sorted_m2 = my_sorted(meetings2, key=lambda m: m[0])
    assert sorted_m2 == [[0, 30], [5, 10], [15, 20]]

    # for...else equivalence
    le1 = [10, 20]
    le2 = [10, 20]
    find_room_with_flag(le1, 5, 30)
    find_room_with_else(le2, 5, 30)
    assert le1 == le2 == [30, 20]

    le3 = [5]
    le4 = [5]
    find_room_with_flag(le3, 10, 15)     # no free room -> append
    find_room_with_else(le4, 10, 15)
    assert le3 == le4 == [5, 15]

    print("All tests passed.")

# =============================================================================
# PYTHON BUILT-INS – REIMPLEMENTATIONS (Exam-04 additions)
# =============================================================================
# Delta file: only the built-ins/methods NEW in Exam-04 relative to Exam-03.
# Covers: any(), all(), min(), max(), sorted(), list(), set(),
#         dict.items(), dict.values(), list.sort().
#
# For len(), ord(), chr(), zip(), range(), sum(), next(), and the string
# methods -> see PYTHON_BUILTINS_INTERNALS.py (Exam-03 file).
#
# Each function is a simplified teaching version. They use other allowed
# built-ins internally (e.g. len()) for brevity — the point is to show the
# algorithm, not to bootstrap Python from zero.
# =============================================================================


# -----------------------------------------------------------------------------
# my_any() – True if at least one element is truthy
# -----------------------------------------------------------------------------
# Short-circuits on the first truthy value. Same as built-in any().
# -----------------------------------------------------------------------------

def my_any(iterable):
    for x in iterable:
        if x:
            return True
    return False


# -----------------------------------------------------------------------------
# my_all() – True if all elements are truthy
# -----------------------------------------------------------------------------
# Short-circuits on the first falsy value. Empty iterable -> True (vacuous).
# -----------------------------------------------------------------------------

def my_all(iterable):
    for x in iterable:
        if not x:
            return False
    return True


# -----------------------------------------------------------------------------
# my_min() – smallest element (optional key=)
# -----------------------------------------------------------------------------
# Single-pass scan. Real min() also accepts multiple positional args
# (min(a, b, c)) — this version only handles the iterable form.
# -----------------------------------------------------------------------------

def my_min(iterable, key=None):
    best = None
    best_key = None
    found = False
    for x in iterable:
        k = key(x) if key else x
        if not found or k < best_key:
            best = x
            best_key = k
            found = True
    if not found:
        raise ValueError("min() arg is an empty sequence")
    return best


# -----------------------------------------------------------------------------
# my_max() – largest element (optional key=)
# -----------------------------------------------------------------------------
# Mirror of my_min(); flips `<` to `>` for the comparison.
# -----------------------------------------------------------------------------

def my_max(iterable, key=None):
    best = None
    best_key = None
    found = False
    for x in iterable:
        k = key(x) if key else x
        if not found or k > best_key:
            best = x
            best_key = k
            found = True
    if not found:
        raise ValueError("max() arg is an empty sequence")
    return best


# -----------------------------------------------------------------------------
# my_sorted() – sorted copy of an iterable (stable insertion sort)
# -----------------------------------------------------------------------------
# Real sorted() uses Timsort (O(n log n), stable). Insertion sort here is
# O(n^2) but simple and stable — good enough for teaching.
# NOTE: the sort itself is implemented without built-in sorted()/.sort().
# -----------------------------------------------------------------------------

def my_sorted(iterable):
    lst = []
    for x in iterable:
        lst.append(x)
    n = len(lst)
    i = 1
    while i < n:
        key = lst[i]
        j = i - 1
        while j >= 0 and lst[j] > key:
            lst[j + 1] = lst[j]
            j -= 1
        lst[j + 1] = key
        i += 1
    return lst


# -----------------------------------------------------------------------------
# my_sort() – sort a list IN-PLACE, returns None (like real list.sort)
# -----------------------------------------------------------------------------
# Same algorithm as my_sorted(), but mutates the original list and returns
# None to match real list.sort() semantics.
# -----------------------------------------------------------------------------

def my_sort(lst):
    n = len(lst)
    i = 1
    while i < n:
        key = lst[i]
        j = i - 1
        while j >= 0 and lst[j] > key:
            lst[j + 1] = lst[j]
            j -= 1
        lst[j + 1] = key
        i += 1
    return None


# -----------------------------------------------------------------------------
# my_list() – convert iterable to a list
# -----------------------------------------------------------------------------
# Real list() can take another list/string/tuple/range/generator.
# -----------------------------------------------------------------------------

def my_list(iterable):
    result = []
    for x in iterable:
        result.append(x)
    return result


# -----------------------------------------------------------------------------
# my_set() – set() as a deduplicated list (SIMPLIFIED)
# -----------------------------------------------------------------------------
# Real set() is hash-table-based (O(1) average `in`, unordered, mutable).
# Without hash()/imports we approximate as a deduplicated list:
#   - same FUNCTIONALITY (dedup)
#   - different PERFORMANCE (`in` is O(n) instead of O(1) average)
#   - order becomes "first occurrence" (a bonus, not a guarantee of real set)
# -----------------------------------------------------------------------------

def my_set(iterable):
    result = []
    for x in iterable:
        found = False
        i = 0
        while i < len(result):
            if result[i] == x:
                found = True
                break
            i += 1
        if not found:
            result.append(x)
    return result


# -----------------------------------------------------------------------------
# my_items() – dict.items() equivalent
# -----------------------------------------------------------------------------
# Returns a list of (key, value) tuples. Real dict.items() returns a view
# object, but iteration semantics are identical.
# -----------------------------------------------------------------------------

def my_items(d):
    result = []
    for k in d:
        result.append((k, d[k]))
    return result


# -----------------------------------------------------------------------------
# my_values() – dict.values() equivalent
# -----------------------------------------------------------------------------
# Returns a list of values. Iterates keys and looks up each value.
# -----------------------------------------------------------------------------

def my_values(d):
    result = []
    for k in d:
        result.append(d[k])
    return result


# -----------------------------------------------------------------------------
# SELF-TEST
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    # my_any
    assert my_any([False, True, False]) is True
    assert my_any([False, False]) is False
    assert my_any([]) is False
    assert my_any(x > 3 for x in [1, 5, 2]) is True

    # my_all
    assert my_all([True, True, True]) is True
    assert my_all([True, False, True]) is False
    assert my_all([]) is True                 # vacuous truth
    assert my_all(x > 0 for x in [1, 5, 2]) is True

    # my_min
    assert my_min([3, 1, 2]) == 1
    assert my_min([3, 1, 2], key=lambda x: -x) == 3
    assert my_min([-1, -5, -3]) == -5
    try:
        my_min([])
        assert False, "expected ValueError"
    except ValueError:
        pass

    # my_max
    assert my_max([3, 1, 2]) == 3
    assert my_max([3, 1, 2], key=lambda x: -x) == 1
    assert my_max([-1, -5, -3]) == -1
    try:
        my_max([])
        assert False, "expected ValueError"
    except ValueError:
        pass

    # my_sorted
    assert my_sorted([3, 1, 2]) == [1, 2, 3]
    assert my_sorted([]) == []
    assert my_sorted("cab") == ['a', 'b', 'c']
    assert my_sorted((5, 2, 8, 1)) == [1, 2, 5, 8]

    # my_sort (in-place, returns None)
    lst = [3, 1, 2]
    r = my_sort(lst)
    assert lst == [1, 2, 3]
    assert r is None

    # my_list
    assert my_list(range(3)) == [0, 1, 2]
    assert my_list("abc") == ['a', 'b', 'c']
    assert my_list([]) == []
    assert my_list((1, 2, 3)) == [1, 2, 3]

    # my_set (order-independent check via my_sorted)
    s = my_set([1, 2, 1, 3, 2])
    assert my_sorted(s) == [1, 2, 3]
    assert len(s) == 3
    assert my_set([]) == []
    assert my_sorted(my_set("aab")) == ['a', 'b']

    # my_items
    d = {'a': 1, 'b': 2}
    items = my_items(d)
    assert len(items) == 2
    assert ('a', 1) in items
    assert ('b', 2) in items
    assert my_items({}) == []

    # my_values
    assert my_sorted(my_values(d)) == [1, 2]
    assert my_values({}) == []

    print("All tests passed.")

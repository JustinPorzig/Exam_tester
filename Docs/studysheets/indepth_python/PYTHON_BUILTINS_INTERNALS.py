# =============================================================================
# PYTHON BUILT-INS – REIMPLEMENTATIONS (Exam-06 additions)
# =============================================================================
# Delta file: built-ins, methods, and syntax NEW in Exam-06 relative to
# Exam-03/04/05. Covers:
#   iter(), next() (without default), min(a, b), max(a, b),
#   dict.pop(key), list.remove(x), set | set (union).
#
# For everything else (len, range, ord, chr, zip, sum, any, all, min/max
# on iterables, sorted, list, set-comprehension, dict.items/values, divmod,
# enumerate, int(str), str(int), s * n, set.add, sorted(key=), for...else),
# see the Exam-03/04/05 internals files.
#
# Educational versions — not for exam use.
# =============================================================================


# -----------------------------------------------------------------------------
# MyIterator + my_iter() + my_next() – the iterator protocol
# -----------------------------------------------------------------------------
# Python's iterator protocol requires two methods:
#   __iter__()  -> returns self (iterator is its own iterable)
#   __next__()  -> returns next element, raises StopIteration at end
# iter(x) calls x.__iter__(); next(it) calls it.__next__().
# -----------------------------------------------------------------------------

class MyIterator:
    def __init__(self, iterable):
        self._items = list(iterable)   # need indexing -> materialize
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._items):
            raise StopIteration
        value = self._items[self._index]
        self._index += 1
        return value


def my_iter(iterable):
    """Simulates iter(): returns an object with __iter__ / __next__."""
    return MyIterator(iterable)


def my_next(iterator):
    """Simulates next(): invokes the iterator's __next__ method."""
    return iterator.__next__()


# -----------------------------------------------------------------------------
# my_min_2arg() / my_max_2arg() – smaller / larger of TWO values
# -----------------------------------------------------------------------------
# The 1-arg form (min(iterable)) was covered in Exam-04. The 2-arg form is
# just a comparison. Used in bridge_finder to build sorted tuples:
#   (min(u, parent), max(u, parent))
# -----------------------------------------------------------------------------

def my_min_2arg(a, b):
    return a if a <= b else b


def my_max_2arg(a, b):
    return a if a >= b else b


# -----------------------------------------------------------------------------
# my_dict_pop() – remove a key and return its value
# -----------------------------------------------------------------------------
# Definition version uses `in`, `[]`, `del` (each covered elsewhere).
# Real dict.pop is O(1) via hash table lookup.
# Below also a list-based version (MyDict) showing the actual "find and
# remove" mechanism — O(n) because we scan the pair list.
# -----------------------------------------------------------------------------

def my_dict_pop(d, key):
    """Definition version — mirrors dict.pop() semantics."""
    if key not in d:
        raise KeyError(key)
    value = d[key]
    del d[key]
    return value


class MyDict:
    """Simplified dict: list of (key, value) pairs. All ops O(n)."""
    def __init__(self):
        self._pairs = []

    def _index_of(self, key):
        i = 0
        while i < len(self._pairs):
            if self._pairs[i][0] == key:
                return i
            i += 1
        return -1

    def __setitem__(self, key, value):
        i = self._index_of(key)
        if i == -1:
            self._pairs.append((key, value))
        else:
            self._pairs[i] = (key, value)

    def __getitem__(self, key):
        i = self._index_of(key)
        if i == -1:
            raise KeyError(key)
        return self._pairs[i][1]

    def __contains__(self, key):
        return self._index_of(key) != -1

    def pop(self, key):
        i = self._index_of(key)
        if i == -1:
            raise KeyError(key)
        _, value = self._pairs.pop(i)
        return value


# -----------------------------------------------------------------------------
# my_list_remove() – remove first occurrence of a value
# -----------------------------------------------------------------------------
# Real list.remove is O(n): find the index, then shift every following
# element left by one (list shrinks from the end). Raises ValueError if
# the value isn't present.
# -----------------------------------------------------------------------------

def my_list_remove(lst, x):
    for i in range(len(lst)):
        if lst[i] == x:
            for j in range(i, len(lst) - 1):
                lst[j] = lst[j + 1]
            lst.pop()
            return
    raise ValueError(f"{x!r} is not in list")


# -----------------------------------------------------------------------------
# my_set_union() – set union (set | set)
# -----------------------------------------------------------------------------
# Real set is hash-based: O(len(a) + len(b)) average. List-based: O(n * m)
# because dedup requires a linear scan for each element. Same semantics:
# result contains every element that appears in EITHER a OR b, no dups.
# -----------------------------------------------------------------------------

def my_set_union(a, b):
    result = []
    for x in a:
        result.append(x)
    for x in b:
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
# NOT REIMPLEMENTED (syntax / type hints / trivial recombinations)
# -----------------------------------------------------------------------------
# - a = b = value    : chained assignment is Python SYNTAX, not a built-in.
#                      The interpreter evaluates RHS once, assigns left→right.
# - int | None       : PEP 604 union-type annotation (Python 3.10+). It is a
#                      type expression, evaluated by type checkers (mypy) and
#                      by typing.get_type_hints() — cannot be "reimplemented".
# - {v for ns in data for v in ns} : nested set comprehension — pure syntax
#                      sugar. The set behavior itself is exam-04 my_set().
# - sorted(dict)     : dict iterates keys, so this is just sorted(list(dict)).
#                      Behavior of sorted() (covered in exam-04) applied to
#                      a dict's key stream.
# -----------------------------------------------------------------------------


# -----------------------------------------------------------------------------
# SELF-TEST
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    # iter / next — basic consumption
    it = my_iter([1, 2, 3])
    assert my_next(it) == 1
    assert my_next(it) == 2
    assert my_next(it) == 3
    try:
        my_next(it)
        assert False, "expected StopIteration"
    except StopIteration:
        pass

    # iter / next — on a string
    it2 = my_iter("ab")
    assert my_next(it2) == 'a'
    assert my_next(it2) == 'b'
    try:
        my_next(it2)
        assert False, "expected StopIteration"
    except StopIteration:
        pass

    # iter / next — on empty
    empty = my_iter([])
    try:
        my_next(empty)
        assert False, "expected StopIteration"
    except StopIteration:
        pass

    # min / max 2-arg
    assert my_min_2arg(3, 5) == 3
    assert my_min_2arg(5, 3) == 3
    assert my_min_2arg(2, 2) == 2
    assert my_min_2arg(-1, 0) == -1
    assert my_max_2arg(3, 5) == 5
    assert my_max_2arg(5, 3) == 5
    assert my_max_2arg(2, 2) == 2
    assert my_max_2arg(-1, 0) == 0

    # dict.pop — definition version
    d = {'a': 1, 'b': 2}
    assert my_dict_pop(d, 'a') == 1
    assert 'a' not in d
    assert d == {'b': 2}
    try:
        my_dict_pop(d, 'z')
        assert False, "expected KeyError"
    except KeyError:
        pass

    # MyDict class — educational list-based version
    md = MyDict()
    md['x'] = 10
    md['y'] = 20
    assert md['x'] == 10
    assert 'x' in md
    assert 'z' not in md
    assert md.pop('x') == 10
    assert 'x' not in md
    try:
        md.pop('x')
        assert False, "expected KeyError"
    except KeyError:
        pass

    # list.remove
    lst = [1, 2, 3, 2, 4]
    my_list_remove(lst, 2)
    assert lst == [1, 3, 2, 4]
    my_list_remove(lst, 2)
    assert lst == [1, 3, 4]
    try:
        my_list_remove(lst, 99)
        assert False, "expected ValueError"
    except ValueError:
        pass

    # set union — order-independent via sorted()
    assert sorted(my_set_union([1, 2], [2, 3])) == [1, 2, 3]
    assert sorted(my_set_union([], [1, 2])) == [1, 2]
    assert sorted(my_set_union([1, 2], [])) == [1, 2]
    assert sorted(my_set_union([], [])) == []
    assert sorted(my_set_union([1, 1], [1, 1])) == [1]

    print("All tests passed.")

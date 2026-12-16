# =============================================================================
# PYTHON BUILT-INS – REIMPLEMENTATIONS
# =============================================================================
# Simplified reimplementations of len(), ord(), chr(), zip() and range()
# to show how they work under the hood. The real built-ins are allowed in
# the Exam-03 — these are for learning only, not for exam use.
# =============================================================================


# -----------------------------------------------------------------------------
# ASCII LOOKUP TABLE
# -----------------------------------------------------------------------------
# 128 characters, index = ASCII code point. Used by my_ord() and my_chr().
# -----------------------------------------------------------------------------

ASCII_TABLE = (
    "\x00\x01\x02\x03\x04\x05\x06\x07"
    "\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
    "\x10\x11\x12\x13\x14\x15\x16\x17"
    "\x18\x19\x1a\x1b\x1c\x1d\x1e\x1f"
    " !\"#$%&'()*+,-./"
    "0123456789:;<=>?"
    "@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_"
    "`abcdefghijklmnopqrstuvwxyz{|}~\x7f"
)  # 128 chars, index = ASCII code point


# -----------------------------------------------------------------------------
# my_len() – count elements
# -----------------------------------------------------------------------------
# Iterates through any iterable and counts elements.
# Real len() is O(1) for str/list/dict (length is stored internally).
# -----------------------------------------------------------------------------

def my_len(obj):
    count = 0
    for _ in obj:
        count += 1
    return count


# -----------------------------------------------------------------------------
# my_ord() – character → code point
# -----------------------------------------------------------------------------
# Linear search in ASCII_TABLE; returns index of the character.
# Real ord() supports full Unicode (not just ASCII).
# -----------------------------------------------------------------------------

def my_ord(ch):
    if len(ch) != 1:
        raise TypeError("ord() expected a character")
    i = 0
    while i < len(ASCII_TABLE):
        if ASCII_TABLE[i] == ch:
            return i
        i += 1
    raise ValueError("character not in ASCII range")


# -----------------------------------------------------------------------------
# my_chr() – code point → character
# -----------------------------------------------------------------------------
# Index into ASCII_TABLE. Inverse of my_ord().
# my_chr(my_ord(ch)) == ch for every ASCII character.
# -----------------------------------------------------------------------------

def my_chr(n):
    if n < 0 or n > 127:
        raise ValueError("chr() arg not in range(128)")
    return ASCII_TABLE[n]


# -----------------------------------------------------------------------------
# my_zip() – pair elements from two sequences
# -----------------------------------------------------------------------------
# Stops at the shorter sequence. Returns a list of tuples.
# Real zip() returns a lazy iterator — wrap with list(zip(...)) for a list.
# -----------------------------------------------------------------------------

def my_zip(a, b):
    result = []
    i = 0
    na = len(a)
    nb = len(b)
    n = na if na < nb else nb
    while i < n:
        result.append((a[i], b[i]))
        i += 1
    return result


# -----------------------------------------------------------------------------
# my_range() – generate a sequence of numbers
# -----------------------------------------------------------------------------
# Handles 1, 2 or 3 arguments plus negative step sizes.
# Real range() is lazy (O(1) memory) — this builds a full list.
# -----------------------------------------------------------------------------

def my_range(start, stop=None, step=1):
    if stop is None:
        start, stop = 0, start
    if step == 0:
        raise ValueError("range() arg 3 must not be zero")

    result = []
    current = start
    if step > 0:
        while current < stop:
            result.append(current)
            current += step
    else:
        while current > stop:
            result.append(current)
            current += step
    return result

# -----------------------------------------------------------------------------
# my_sum() – sum all elements of an iterable
# -----------------------------------------------------------------------------
# Works with any iterable of numbers. Real sum() also accepts a start value.
# -----------------------------------------------------------------------------

def my_sum(iterable):
    total = 0
    for x in iterable:
        total += x
    return total


# -----------------------------------------------------------------------------
# my_find() – find substring in a string
# -----------------------------------------------------------------------------
# Returns index of `sub` in `s`, or -1 if not found. Optional `start` like
# str.find. Uses naive linear search (real find is optimized, but same result).
# -----------------------------------------------------------------------------

def my_find(s, sub, start=0):
    n = my_len(s)
    m = my_len(sub)
    i = start
    while i <= n - m:
        j = 0
        while j < m and s[i + j] == sub[j]:
            j += 1
        if j == m:
            return i
        i += 1
    return -1


# -----------------------------------------------------------------------------
# my_upper() / my_lower() – convert case of ASCII letters
# -----------------------------------------------------------------------------
# Only ASCII (a-z / A-Z). Real str.upper()/lower() handle Unicode too (é, ß).
# Uses my_ord / my_chr internally -> fully self-contained (no built-ins).
# -----------------------------------------------------------------------------

def my_upper(s):
    result = ""
    for ch in s:
        if 'a' <= ch <= 'z':
            result += my_chr(my_ord(ch) - 32)
        else:
            result += ch
    return result


def my_lower(s):
    result = ""
    for ch in s:
        if 'A' <= ch <= 'Z':
            result += my_chr(my_ord(ch) + 32)
        else:
            result += ch
    return result


# -----------------------------------------------------------------------------
# my_join() – concatenate strings with a separator
# -----------------------------------------------------------------------------
# Real str.join() works with any iterable; this expects an iterable of strings.
# -----------------------------------------------------------------------------

def my_join(sep, parts):
    result = ""
    first = True
    for part in parts:
        if not first:
            result += sep
        result += part
        first = False
    return result


# -----------------------------------------------------------------------------
# my_get() – dict access with default
# -----------------------------------------------------------------------------
# Dict.get(key, default) equivalent. Real dict.get is O(1) via hashing.
# -----------------------------------------------------------------------------

def my_get(d, key, default=None):
    if key in d:
        return d[key]
    return default

# -----------------------------------------------------------------------------
# SELF-TEST
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    # my_len
    assert my_len("abc") == 3
    assert my_len([1, 2, 3]) == 3
    assert my_len("") == 0

    # my_ord
    assert my_ord('A') == 65
    assert my_ord('a') == 97
    assert my_ord('0') == 48

    # my_chr
    assert my_chr(65) == 'A'
    assert my_chr(97) == 'a'
    assert my_chr(48) == '0'
    assert my_chr(my_ord('Z')) == 'Z'

    # my_zip
    assert my_zip("abc", "xyz") == [('a', 'x'), ('b', 'y'), ('c', 'z')]
    assert my_zip("ab", "xyz") == [('a', 'x'), ('b', 'y')]
    assert my_zip([], [1, 2, 3]) == []

    # my_range
    assert my_range(5) == [0, 1, 2, 3, 4]
    assert my_range(2, 5) == [2, 3, 4]
    assert my_range(0, 10, 3) == [0, 3, 6, 9]
    assert my_range(5, 0, -1) == [5, 4, 3, 2, 1]
    assert my_range(5, 0) == []
    assert my_range(0, 5, -1) == []
    
    # my_sum
    assert my_sum([1, 2, 3]) == 6
    assert my_sum([]) == 0
    assert my_sum(1 for _ in range(5)) == 5   # generator

    # my_find
    assert my_find("abc", "b") == 1
    assert my_find("abc", "z") == -1
    assert my_find("abcabc", "a", 1) == 3
    assert my_find("abc", "") == 0

    # my_upper / my_lower
    assert my_upper("aBc1") == "ABC1"
    assert my_lower("AbC1") == "abc1"
    assert my_upper("") == ""
    assert my_lower("123") == "123"

    # my_join
    assert my_join(",", ["a", "b", "c"]) == "a,b,c"
    assert my_join("", ["a", "b"]) == "ab"
    assert my_join("-", ["a"]) == "a"
    assert my_join("-", []) == ""

    # my_get
    assert my_get({"a": 1}, "a") == 1
    assert my_get({"a": 1}, "b", 0) == 0
    assert my_get({}, "x") is None

    print("All tests passed.")


# -----------------------------------------------------------------------------
# NOT REIMPLEMENTED
# -----------------------------------------------------------------------------
# next() – needs the iterator protocol (__next__ / StopIteration), which
#          requires either imports or class definitions. Not practical to
#          reimplement as a standalone function.
#
# List methods (append / insert / pop / extend) – work on mutable lists via
#   internal buffer management (O(1) amortized). Not educational to fake with
#   slicing. Just use the real methods — they're part of the language.
# -----------------------------------------------------------------------------

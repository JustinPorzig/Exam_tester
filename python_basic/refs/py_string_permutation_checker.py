"""Referenzlösung: py_string_permutation_checker (Rank 03, Level 4)."""


def string_permutation_checker(s1, s2):
    """Case-sensitive Permutations-Prüfung; Whitespace/Satzzeichen zählen mit."""
    if len(s1) != len(s2):
        return False
    counts = {}
    for c in s1:
        counts[c] = counts.get(c, 0) + 1
    for c in s2:
        if counts.get(c, 0) == 0:
            return False
        counts[c] -= 1
    return True
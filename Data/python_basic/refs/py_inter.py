"""Referenzlösung: py_inter (Rank 03, Level 3)."""


def inter(s1, s2):
    """Gemeinsame Zeichen, einmalig, in der Reihenfolge von s1."""
    s2_set = set(s2)
    seen = set()
    result = []
    for c in s1:
        if c in s2_set and c not in seen:
            seen.add(c)
            result.append(c)
    return "".join(result)
"""Referenzlösung: py_anagram (Rank 03, Level 4)."""


def anagram(s1, s2):
    """Prüft Anagramm: Groß-/Kleinschreibung und Leerzeichen ignoriert."""
    def norm(s):
        return "".join(c.lower() for c in s if c != " ")

    a, b = norm(s1), norm(s2)
    if len(a) != len(b):
        return False
    counts = {}
    for c in a:
        counts[c] = counts.get(c, 0) + 1
    for c in b:
        if counts.get(c, 0) == 0:
            return False
        counts[c] -= 1
    return True
"""Referenzlösung: py_hidenp (Rank 03, Level 3)."""


def hidenp(small, big):
    """Case-sensible Teilfolgen-Prüfung (zwei Zeiger in einem Durchlauf)."""
    it = iter(big)
    return all(any(ch == c for ch in it) for c in small)
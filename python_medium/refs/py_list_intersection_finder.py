"""Referenzlösung: py_list_intersection_finder (Rank 04, Level 2)."""


def list_intersection_finder(lists):
    """Schneidet beliebig viele (sortierte) Listen auf gemeinsame Elemente;
    Ergebnis aufsteigend sortiert und eindeutig. Leere Eingabe → []."""
    if not lists:
        return []
    common = None
    for lst in lists:
        current = set(lst)
        common = current if common is None else common & current
    return sorted(common)
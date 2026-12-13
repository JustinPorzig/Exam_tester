"""Referenzlösung: py_merge_sorted_lists (Rank 04, Level 2).

Verbotene Funktionen sorted(), .sort() und heapq.merge() werden bewusst
NICHT verwendet – Teilsortierung durch Paarweises-Vereinigen (Divide & Conquer).
"""


def _merge_two(a, b):
    """Vereinigt zwei sortierte Listen in einer Zeile (Zwei-Zeiger)."""
    result = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    while i < len(a):
        result.append(a[i])
        i += 1
    while j < len(b):
        result.append(b[j])
        j += 1
    return result


def merge_sorted_lists(lists):
    """Vereinigt k sortierte Listen zu einer einzigen sortierten Liste."""
    if not lists:
        return []
    current = [list(lst) for lst in lists]
    while len(current) > 1:
        nxt = []
        for i in range(0, len(current) - 1, 2):
            nxt.append(_merge_two(current[i], current[i + 1]))
        if len(current) % 2 == 1:
            nxt.append(list(current[-1]))
        current = nxt
    return current[0]
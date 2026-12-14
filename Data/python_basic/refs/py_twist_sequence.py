"""Referenzlösung: py_twist_sequence (Rank 03, Level 5)."""


def twist_sequence(arr, k):
    """Rotiert eine Liste nach rechts um k (k darf größer als n sein)."""
    n = len(arr)
    if n == 0:
        return []
    k %= n
    if k == 0:
        return list(arr)
    return list(arr[-k:]) + list(arr[:-k])
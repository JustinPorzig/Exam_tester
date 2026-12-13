"""Referenzlösung: py_array_rotation_detector (Rank 04, Level 1).

Verbotene Funktion collections.deque.rotate() wird bewusst NICHT verwendet.
"""


def array_rotation_detector(arr1, arr2):
    """True, wenn arr2 eine zyklische Drehung (links oder rechts) von arr1 ist."""
    if len(arr1) != len(arr2):
        return False
    n = len(arr1)
    if n == 0:
        return True
    doubled = list(arr1) + list(arr1)
    target = list(arr2)
    for i in range(n):
        if doubled[i:i + n] == target:
            return True
    return False
"""Referenzlösung: py_shadow_merge (Rank 03, Level 4)."""


def shadow_merge(list1, list2):
    """Vereinigt zwei aufsteigend sortierte Listen (Zwei-Zeiger, O(n+m))."""
    result = []
    i = j = 0
    while i < len(list1) and j < len(list2):
        if list1[i] <= list2[j]:
            result.append(list1[i])
            i += 1
        else:
            result.append(list2[j])
            j += 1
    while i < len(list1):
        result.append(list1[i])
        i += 1
    while j < len(list2):
        result.append(list2[j])
        j += 1
    return result
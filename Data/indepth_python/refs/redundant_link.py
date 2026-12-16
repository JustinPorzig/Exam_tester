"""Referenzlösung: redundant_link (Rank 06, Level 1)."""


def redundant_link(edges):
    """Union-Find: die erste Kante, die einen Zyklus schließt, ist überflüssig."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            return [u, v]
        parent[ru] = rv
    return []
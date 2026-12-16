"""Referenzlösung: union_find_system (Rank 06, Level 2)."""


class UnionFind:
    """Disjunkte Mengen mit Path-Compression und Rang-Heuristik.
    union liefert True nur beim tatsächlichen Merge."""

    def __init__(self, n):
        self._parent = list(range(n))
        self._rank = [0] * n

    def find(self, x):
        root = x
        while self._parent[root] != root:
            root = self._parent[root]
        while self._parent[x] != root:
            self._parent[x], x = root, self._parent[x]
        return root

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self._rank[rx] < self._rank[ry]:
            rx, ry = ry, rx
        self._parent[ry] = rx
        if self._rank[rx] == self._rank[ry]:
            self._rank[rx] += 1
        return True

    def connected(self, x, y):
        return self.find(x) == self.find(y)
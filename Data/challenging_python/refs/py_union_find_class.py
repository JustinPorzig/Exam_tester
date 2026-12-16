"""Referenzlösung: py_union_find_class (Rank 05, Level 1)."""


class UnionFind:
    """Disjakte Mengen (Union-Find) mit Pfadkompression, Konstruktor ohne
    Argumente – die Auftrags-Beispiele der Seite verwenden ``UnionFind()``.

    Der Auftrag lässt den Rückgabetyp von ``union`` offen (bool vs. None –
    von der Seite selbst als "unverified" markiert); diese Referenz gibt
    ``None`` zurück und der Harness prüft den Rückgabewert bewusst nicht.
    """

    def __init__(self):
        self._parent = {}

    def find(self, x):
        self._parent.setdefault(x, x)
        root = x
        while self._parent[root] != root:
            root = self._parent[root]
        while self._parent[x] != root:
            self._parent[x], x = root, self._parent[x]
        return root

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx != ry:
            self._parent[ry] = rx

    def connected(self, x, y):
        return self.find(x) == self.find(y)
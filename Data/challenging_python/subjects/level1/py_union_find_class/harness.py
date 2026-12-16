#!/usr/bin/env python3
"""Harness: py_union_find_class (Rank 05, Level 1)

class UnionFind:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_union_find_class'
FUNC_NAMES = ['UnionFind', 'py_union_find_class']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('uf = UnionFind(); uf.union(1, 2); uf.connected(1, 2)', 'True'),
    ('uf = UnionFind(); uf.union(1, 2); uf.connected(1, 3)', 'False'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    cls = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'UnionFind': cls}, sort_lists=False)
    uf = cls()
    uf.union(1, 2)
    testlib.check("connected(1, 2) nach union → True", uf.connected(1, 2), True)
    testlib.check("connected(1, 3) ohne union → False", uf.connected(1, 3), False)
    uf.union(2, 3)
    testlib.check("transitiver Merge: connected(1, 3)", uf.connected(1, 3), True)
    testlib.check("selbst verbunden: connected(4, 4)", uf.connected(4, 4), True)
    testlib.check("ungesehenes Element getrennt: connected(1, 7)", uf.connected(1, 7), False)
    testlib.check("find gleich für verbundene Elemente", uf.find(1) == uf.find(3), True)
    testlib.check("find verschieden für getrennte Mengen", uf.find(1) != uf.find(7), True)
    testlib.check("find idempotent", uf.find(uf.find(1)) == uf.find(1), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

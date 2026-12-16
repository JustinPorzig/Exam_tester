#!/usr/bin/env python3
"""Harness: union_find_system (Rank 06, Level 2)

class UnionFind:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'union_find_system'
FUNC_NAMES = ['UnionFind', 'union_find_system']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('uf = UnionFind(5); uf.connected(0, 1)', 'False'),
    ('uf = UnionFind(5); uf.union(0, 1)', 'True'),
    ('uf = UnionFind(5); uf.union(0, 1); uf.connected(0, 1)', 'True'),
    ('uf = UnionFind(5); uf.union(0, 1); uf.union(1, 2); uf.connected(0, 2)', 'True'),
    ('uf = UnionFind(5); uf.union(0, 1); uf.union(0, 1)', 'False'),
    ('uf = UnionFind(3); uf.union(0, 1); uf.union(1, 2); uf.find(0) == uf.find(2)', 'True'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    cls = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'UnionFind': cls}, sort_lists=False)
    uf = cls(4)
    uf.union(0, 1)
    uf.union(2, 3)
    testlib.check("getrennte mengen", uf.connected(0, 3), False)
    testlib.check("union verbindet → True", uf.union(1, 2), True)
    testlib.check("erneute union gleicher menge → False", uf.union(0, 3), False)
    testlib.check("connected nach merge", uf.connected(0, 3), True)
    testlib.check("self connected", cls(1).connected(0, 0), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

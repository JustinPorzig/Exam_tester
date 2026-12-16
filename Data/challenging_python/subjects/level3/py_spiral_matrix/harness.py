#!/usr/bin/env python3
"""Harness: py_spiral_matrix (Rank 05, Level 3)

def generate_spiral(n: int) -> list[list[int]]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_spiral_matrix'
FUNC_NAMES = ['generate_spiral', 'py_spiral_matrix', 'spiral_matrix']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('generate_spiral(3)', '[[1, 2, 3], [8, 9, 4], [7, 6, 5]]'),
    ('generate_spiral(1)', '[[1]]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'generate_spiral': func}, sort_lists=False)
    testlib.check("n=2", func(2), [[1, 2], [4, 3]])
    testlib.check("n=4", func(4), [[1, 2, 3, 4], [12, 13, 14, 5], [11, 16, 15, 6], [10, 9, 8, 7]])
    testlib.check("n=0", func(0), [])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

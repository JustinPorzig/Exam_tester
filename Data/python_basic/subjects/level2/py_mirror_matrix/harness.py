#!/usr/bin/env python3
"""Harness: py_mirror_matrix (Rank 03, Level 2)

    def mirror_matrix(matrix: list[list[int]]) -> list[list[int]]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_mirror_matrix'
FUNC_NAMES = ['mirror_matrix', 'py_mirror_matrix']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('mirror_matrix([[1,2,3],[4,5,6]])', '[[3,2,1],[6,5,4]]'),
    ('mirror_matrix([[1,2],[3,4],[5,6]])', '[[2,1],[4,3],[6,5]]'),
    ('mirror_matrix([[7]])', '[[7]]'),
    ('mirror_matrix([[1,2,3,4]])', '[[4,3,2,1]]'),
    ('mirror_matrix([[-1,-2],[-3,-4]])', '[[-2,-1],[-4,-3]]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Leere Matrix", func([]), [])
    testlib.check("Zackige Zeilen", func([[1, 2], [], [3, 4]]), [[2, 1], [], [4, 3]])
    m = [[1, 2, 3], [4, 5, 6]]
    testlib.check("Original wird nicht verändert (Ergebnis)", func(m), [[3, 2, 1], [6, 5, 4]])
    testlib.check("Original bleibt erhalten", m, [[1, 2, 3], [4, 5, 6]])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: py_prism_detector (Rank 05, Level 2)

def prism_detector(grid: list[str], pattern: str):

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_prism_detector'
FUNC_NAMES = ['prism_detector', 'py_prism_detector']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('prism_detector(["CAT", "A..", "T.."], "CAT")', '[(0, 0, "H"), (0, 0, "V")]'),
    ('prism_detector(["HELLO", "WORLD"], "LO")', '[(0, 2, "D2"), (0, 3, "H"), (1, 3, "D2-")]'),
    ('prism_detector([], "CAT")', '[]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'prism_detector': func}, sort_lists=True)
    testlib.check("leeres pattern → []", func(["AB"], ""), [])
    testlib.check("leeres grid → []", func([], "AB"), [])
    testlib.check("D1-Diagonale", sorted(func(["A.", ".A"], "AA")), sorted([(0, 0, "D1"), (1, 1, "D1-")]))
    testlib.check("D2-Diagonale", sorted(func([".A", "A."], "AA")), sorted([(0, 1, "D2"), (1, 0, "D2-")]))
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

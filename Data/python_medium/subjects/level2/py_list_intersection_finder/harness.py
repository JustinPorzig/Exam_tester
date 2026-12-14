#!/usr/bin/env python3
"""Harness: py_list_intersection_finder (Rank 04, Level 2)

    def list_intersection_finder(lists: list[list[int]]) -> list[int]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_list_intersection_finder'
FUNC_NAMES = ['list_intersection_finder', 'py_list_intersection_finder']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('list_intersection_finder([[1, 2, 3], [2, 3, 4], [2, 3, 5]])', '[2, 3]'),
    ('list_intersection_finder([[1, 2, 3, 4], [2, 4, 6, 8], [4, 8, 12]])', '[4]'),
    ('list_intersection_finder([[1, 1, 2, 3], [1, 2, 2, 3], [1, 2, 3, 3]])', '[1, 2, 3]'),
    ('list_intersection_finder([[1, 2, 3], [4, 5, 6]])', '[]'),
    ('list_intersection_finder([])', '[]'),
    ('list_intersection_finder([[1, 2, 3], []])', '[]'),
    ('list_intersection_finder([[5]])', '[5]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Negative Zahlen", func([[-5, -3, -1], [-3, -1, 0]]), [-3, -1])
    testlib.check("Leere Liste in der Mitte", func([[1, 2], [], [1, 2]]), [])
    testlib.check("Mehrere Überschneidungen", func([[1, 2, 3, 4, 5], [2, 4, 6, 8], [1, 2, 3]]), [2])
    testlib.check("Eine Liste", func([[7]]), [7])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: py_merge_sorted_lists (Rank 04, Level 2)

    def merge_sorted_lists(lists: list[list[int]]) -> list[int]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_merge_sorted_lists'
FUNC_NAMES = ['merge_sorted_lists', 'py_merge_sorted_lists']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('merge_sorted_lists([[1, 3, 5], [2, 4, 6]])', '[1, 2, 3, 4, 5, 6]'),
    ('merge_sorted_lists([[1, 5, 9], [2, 3, 8], [4, 6, 7]])', '[1, 2, 3, 4, 5, 6, 7, 8, 9]'),
    ('merge_sorted_lists([[5], [1, 3], [2, 4]])', '[1, 2, 3, 4, 5]'),
    ('merge_sorted_lists([[1, 1, 2], [2, 3, 3]])', '[1, 1, 2, 2, 3, 3]'),
    ('merge_sorted_lists([[], [1, 2, 3]])', '[1, 2, 3]'),
    ('merge_sorted_lists([[]])', '[]'),
    ('merge_sorted_lists([[-5, -1, 0], [-3, 2, 4]])', '[-5, -3, -1, 0, 2, 4]'),
    ('merge_sorted_lists([[10], [10], [10]])', '[10, 10, 10]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Leere Eingabe", func([]), [])
    testlib.check("Liste mit leerer Liste", func([[]]), [])
    testlib.check("Alle gleich", func([[2, 2], [2, 2]]), [2, 2, 2, 2])
    testlib.check("Mehrspaltig", func([[1], [2], [0]]), [0, 1, 2])
    testlib.check("Einzelne Liste", func([[1, 2, 3]]), [1, 2, 3])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

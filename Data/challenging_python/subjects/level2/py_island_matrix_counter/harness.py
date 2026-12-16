#!/usr/bin/env python3
"""Harness: py_island_matrix_counter (Rank 05, Level 2)

def island_matrix_counter(matrix: list[list[str]]) -> int:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_island_matrix_counter'
FUNC_NAMES = ['island_matrix_counter', 'py_island_matrix_counter']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('island_matrix_counter([["1", "1", "1", "1", "0"], ["1", "1", "1", "0", "0"], ["1", "1", "1", "1", "0"], ["0", "0", "0", "0", "0"]])', '1'),
    ('island_matrix_counter([["1", "1", "0", "0", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "1", "0", "0"], ["0", "0", "0", "1", "1"]])', '3'),
    ('island_matrix_counter([])', '0'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'island_matrix_counter': func}, sort_lists=False)
    testlib.check("nur Wasser", func([["0", "0"], ["0", "0"]]), 0)
    testlib.check("nur Land", func([["1", "1", "1"], ["1", "1", "1"]]), 1)
    testlib.check("diagonal ≠ verbunden", func([["1", "0"], ["0", "1"]]), 2)
    testlib.check("leere Zeile", func([[]]), 0)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

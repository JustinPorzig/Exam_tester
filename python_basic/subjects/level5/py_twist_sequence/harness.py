#!/usr/bin/env python3
"""Harness: py_twist_sequence (Rank 03, Level 5)

    def twist_sequence(arr: list[int], k: int) -> list[int]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_twist_sequence'
FUNC_NAMES = ['twist_sequence', 'py_twist_sequence']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('twist_sequence([1,2,3,4,5], 2)', '[4,5,1,2,3]'),
    ('twist_sequence([1,2,3], 1)', '[3,1,2]'),
    ('twist_sequence([1,2,3,4], 0)', '[1,2,3,4]'),
    ('twist_sequence([1,2,3], 5)', '[2,3,1]'),
    ('twist_sequence([], 3)', '[]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("k = Länge", func([1, 2, 3], 3), [1, 2, 3])
    testlib.check("k > 2n", func([1, 2, 3], 7), [3, 1, 2])
    testlib.check("Ein Element", func([5], 3), [5])
    testlib.check("Leere Liste", func([], 5), [])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

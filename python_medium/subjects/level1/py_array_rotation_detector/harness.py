#!/usr/bin/env python3
"""Harness: py_array_rotation_detector (Rank 04, Level 1)

    def array_rotation_detector(arr1: list, arr2: list) -> bool:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_array_rotation_detector'
FUNC_NAMES = ['array_rotation_detector', 'py_array_rotation_detector']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('array_rotation_detector([1, 2, 3, 4, 5], [4, 5, 1, 2, 3])', 'True'),
    ('array_rotation_detector([1, 2, 3, 4, 5], [5, 1, 2, 3, 4])', 'True'),
    ('array_rotation_detector([1, 2, 3], [3, 2, 1])', 'False'),
    ('array_rotation_detector([1, 2], [1, 2, 3])', 'False'),
    ('array_rotation_detector([], [])', 'True'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Links-Drehung", func([1, 2, 3], [2, 3, 1]), True)
    testlib.check("Identisch", func([1, 2], [1, 2]), True)
    testlib.check("Duplikate, echte Drehung", func([1, 1, 2], [1, 2, 1]), True)
    testlib.check("Duplikate, andere Drehung", func([1, 1, 2], [2, 1, 1]), True)
    testlib.check("Gleiche Elemente, keine Drehung", func([1, 2, 3], [1, 3, 2]), False)
    testlib.check("Ein Element", func([1], [1]), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

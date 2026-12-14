#!/usr/bin/env python3
"""Harness: py_shadow_merge (Rank 03, Level 4)

    def shadow_merge(list1: list[int], list2: list[int]) -> list[int]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_shadow_merge'
FUNC_NAMES = ['shadow_merge', 'py_shadow_merge']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('shadow_merge([1,3,5], [2,4,6])', '[1,2,3,4,5,6]'),
    ('shadow_merge([1,2,3], [4,5,6])', '[1,2,3,4,5,6]'),
    ('shadow_merge([1], [2,3,4])', '[1,2,3,4]'),
    ('shadow_merge([], [1,2,3])', '[1,2,3]'),
    ('shadow_merge([1,1,2], [1,3,3])', '[1,1,1,2,3,3]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Beide leer", func([], []), [])
    testlib.check("Eine leer", func([], [1, 2]), [1, 2])
    testlib.check("Negative Zahlen", func([-5, -1], [-3, 0]), [-5, -3, -1, 0])
    testlib.check("Gleiche Werte", func([1, 1], [1, 1]), [1, 1, 1, 1])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: py_sliding_window_maximum (Rank 04, Level 4)

    def sliding_window_maximum(nums: list[int], k: int) -> list[int]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_sliding_window_maximum'
FUNC_NAMES = ['sliding_window_maximum', 'py_sliding_window_maximum']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('sliding_window_maximum([1, 3, -1, -3, 5, 3, 6, 7], 3)', '[3, 3, 5, 5, 6, 7]'),
    ('sliding_window_maximum([1, 2, 3, 4, 5], 2)', '[2, 3, 4, 5]'),
    ('sliding_window_maximum([5, 4, 3, 2, 1], 1)', '[5, 4, 3, 2, 1]'),
    ('sliding_window_maximum([1, 2, 3], 3)', '[3]'),
    ('sliding_window_maximum([1, 2, 3], 4)', '[]'),
    ('sliding_window_maximum([], 2)', '[]'),
    ('sliding_window_maximum([1, 2, 3], 0)', '[]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("k negativ", func([1, 2, 3], -1), [])
    testlib.check("Alle gleich", func([5, 5, 5], 2), [5, 5])
    testlib.check("Streifend fallend", func([5, 4, 3], 2), [5, 4])
    testlib.check("Streifend steigend", func([1, 2, 3], 2), [2, 3])
    testlib.check("Ein Element", func([7], 1), [7])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: redundant_link (Rank 06, Level 1)

def redundant_link(edges: list[list[int]]) -> list[int]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'redundant_link'
FUNC_NAMES = ['redundant_link']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('redundant_link([[1, 2], [1, 3], [2, 3]])', '[2, 3]'),
    ('redundant_link([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]])', '[1, 4]'),
    ('redundant_link([[1, 4], [3, 4], [1, 3], [1, 2], [4, 5]])', '[1, 3]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'redundant_link': func}, sort_lists=False)
    testlib.check("doppelte Kante", func([[1, 2], [2, 3], [1, 2]]), [1, 2])
    testlib.check("größere Schleife", func([[1, 2], [2, 3], [3, 4], [4, 5], [1, 3]]), [1, 3])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

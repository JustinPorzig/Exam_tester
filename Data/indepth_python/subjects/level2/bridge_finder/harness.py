#!/usr/bin/env python3
"""Harness: bridge_finder (Rank 06, Level 2)

def bridge_finder(graph: dict[int, list[int]]) -> list[tuple[int, int]]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'bridge_finder'
FUNC_NAMES = ['bridge_finder']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('bridge_finder({0: [1, 2], 1: [0, 2], 2: [0, 1]})', '[]'),
    ('bridge_finder({0: [1], 1: [0, 2], 2: [1]})', '[(0, 1), (1, 2)]'),
    ('bridge_finder({0: [1, 2], 1: [0, 2, 3], 2: [0, 1], 3: [1]})', '[(1, 3)]'),
    ('bridge_finder({})', '[]'),
    ('bridge_finder({0: [1], 1: [0]})', '[(0, 1)]'),
    ('bridge_finder({0: [1, 2], 1: [0, 2, 3, 4], 2: [0, 1], 3: [1, 4], 4: [1, 3]})', '[]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'bridge_finder': func}, sort_lists=True)
    testlib.check("isolierte knoten", func({0: [], 1: []}), [])
    testlib.check("einzelner knoten", func({0: []}), [])
    testlib.check("zwei komponenten, beide brücken", func({0: [1], 1: [0], 2: [3], 3: [2]}), [(0, 1), (2, 3)])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

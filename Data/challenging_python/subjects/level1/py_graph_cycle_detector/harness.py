#!/usr/bin/env python3
"""Harness: py_graph_cycle_detector (Rank 05, Level 1)

def py_graph_cycle_detector(graph: dict[int, list[int]]) -> bool:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_graph_cycle_detector'
FUNC_NAMES = ['py_graph_cycle_detector', 'graph_cycle_detector']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('py_graph_cycle_detector({0: [1], 1: [2], 2: [0]})', 'True'),
    ('py_graph_cycle_detector({0: [1], 1: [2], 2: []})', 'False'),
    ('py_graph_cycle_detector({})', 'False'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'py_graph_cycle_detector': func}, sort_lists=False)
    testlib.check("self-loop → True", func({0: [0]}), True)
    testlib.check("zwei Komponenten, eine zyklisch", func({0: [1], 1: [0], 2: [3], 3: []}), True)
    testlib.check("azyklische Kette", func({0: [1], 1: [2], 2: [3]}), False)
    testlib.check("Knoten ohne Kanten", func({0: [], 1: []}), False)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

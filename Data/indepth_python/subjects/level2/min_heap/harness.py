#!/usr/bin/env python3
"""Harness: min_heap (Rank 06, Level 2)

class MinHeap:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'min_heap'
FUNC_NAMES = ['MinHeap', 'min_heap']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('h = MinHeap(); h.push(5); h.push(3); h.push(8); h.peek()', '3'),
    ('h = MinHeap(); h.push(5); h.push(3); h.push(8); h.pop()', '3'),
    ('h = MinHeap(); h.push(5); h.push(3); h.push(8); h.pop(); h.peek()', '5'),
    ('h = MinHeap(); h.push(5); h.push(3); h.push(8); h.size()', '3'),
    ('h = MinHeap(); h.pop()', 'None'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    cls = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'MinHeap': cls}, sort_lists=False)
    h = cls()
    for v in (5, 3, 8, 1, 9, 2):
        h.push(v)
    testlib.check("pop-Reihenfolge aufsteigend", [h.pop() for _ in range(6)], [1, 2, 3, 5, 8, 9])
    h2 = cls()
    h2.push(7)
    h2.push(7)
    testlib.check("duplicates", [h2.pop(), h2.pop(), h2.pop()], [7, 7, None])
    testlib.check("size nach pops", h2.size(), 0)
    h3 = cls()
    h3.push(4)
    testlib.check("peek-wert", h3.peek(), 4)
    testlib.check("peek entfernt nicht", h3.size(), 1)
    testlib.check("pop leert", h3.pop(), 4)
    testlib.check("pop auf leer → None", h3.pop(), None)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

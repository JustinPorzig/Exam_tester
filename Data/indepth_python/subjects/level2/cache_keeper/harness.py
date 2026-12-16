#!/usr/bin/env python3
"""Harness: cache_keeper (Rank 06, Level 2)

class CacheKeeper:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'cache_keeper'
FUNC_NAMES = ['CacheKeeper', 'cache_keeper']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('c = CacheKeeper(2); c.put(1, 1); c.put(2, 2); c.get(1)', '1'),
    ('c = CacheKeeper(2); c.put(1, 1); c.put(2, 2); c.put(3, 3); c.get(1)', '-1'),
    ('c = CacheKeeper(2); c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3); c.get(2)', '-1'),
    ('c = CacheKeeper(2); c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3); c.get(1)', '1'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    cls = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'CacheKeeper': cls}, sort_lists=False)
    c0 = cls(1)
    c0.put(1, 1)
    c0.put(2, 2)
    testlib.check("capacity 1 verdrängt", c0.get(1), -1)
    c = cls(2)
    testlib.check("miss → -1", c.get(7), -1)
    c.put(1, 1)
    c.put(1, 5)
    testlib.check("update vorhandenen keys", c.get(1), 5)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

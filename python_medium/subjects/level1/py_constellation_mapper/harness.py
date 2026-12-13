#!/usr/bin/env python3
"""Harness: py_constellation_mapper (Rank 04, Level 1)

    def constellation_mapper(stars: list[tuple[int, int]], dim: int) -> list[str]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_constellation_mapper'
FUNC_NAMES = ['constellation_mapper', 'py_constellation_mapper']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('constellation_mapper([(0, 0), (1, 1), (2, 2)], 3)', "['*..', '.*.', '..*']"),
    ('constellation_mapper([(1, 1), (0, 1), (2, 1), (1, 0), (1, 2)], 3)', "['.*.', '***', '.*.']"),
    ('constellation_mapper([], 2)', "['..', '..']"),
    ('constellation_mapper([(0, 0), (0, 0), (1, 1)], 2)', "['*.', '.*']"),
    ('constellation_mapper([(0, 0), (5, 5)], 3)', "['*..', '...', '...']"),
    ('constellation_mapper([(1, 0), (1, 1), (1, 2)], 3)', "['...', '***', '...']"),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Negative Koordinaten ignoriert", func([(-1, 0), (0, -1), (0, 0)], 2), ["*.", ".."])
    testlib.check("dim=0", func([(0, 0)], 0), [])
    testlib.check("Alles außerhalb", func([(5, 5)], 2), ["..", ".."])
    testlib.check("dim=1", func([(0, 0)], 1), ["*"])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

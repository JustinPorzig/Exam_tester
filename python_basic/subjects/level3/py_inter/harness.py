#!/usr/bin/env python3
"""Harness: py_inter (Rank 03, Level 3)

    def inter(s1: str, s2: str) -> str:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_inter'
FUNC_NAMES = ['inter', 'py_inter']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('inter("hello", "world")', '"lo"'),
    ('inter("banana", "band")', '"ban"'),
    ('inter("abcabc", "bc")', '"bc"'),
    ('inter("abc", "xyz")', '""'),
    ('inter("", "abc")', '""'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Gleiche Zeichenketten", func("abc", "abc"), "abc")
    testlib.check("Duplikate in s1", func("aaaa", "aa"), "a")
    testlib.check("Reihenfolge folgt s1", func("abba", "ba"), "ab")
    testlib.check("Leere Eingabe", func("", ""), "")
    testlib.check("Leere zweite Zeichenkette", func("abc", ""), "")
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: py_hidenp (Rank 03, Level 3)

    def hidenp(small: str, big: str) -> bool:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_hidenp'
FUNC_NAMES = ['hidenp', 'py_hidenp']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('hidenp("abc", "a1b2c3")', 'True'),
    ('hidenp("ace", "abcde")', 'True'),
    ('hidenp("aec", "abcde")', 'False'),
    ('hidenp("", "abc")', 'True'),
    ('hidenp("abc", "ab")', 'False'),
    ('hidenp("aaaa", "aaa")', 'False'),
    ('hidenp("sing","subsequence testing")', 'True'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Groß-/Kleinschreibung zählt", func("ABC", "abcde"), False)
    testlib.check("Leere Teilmenge", func("", ""), True)
    testlib.check("Mehrfachvorkommen", func("abc", "abcabc"), True)
    testlib.check("Keine Teilmenge", func("ax", "abc"), False)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

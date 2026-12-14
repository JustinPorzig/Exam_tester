#!/usr/bin/env python3
"""Harness: py_palindrome_partitioner (Rank 04, Level 3)

    def palindrome_partitioner(s: str) -> int:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_palindrome_partitioner'
FUNC_NAMES = ['palindrome_partitioner', 'py_palindrome_partitioner']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('palindrome_partitioner("aab")', '1'),
    ('palindrome_partitioner("aba")', '0'),
    ('palindrome_partitioner("abc")', '2'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Leerer String", func(""), 0)
    testlib.check("Einzelbuchstabe", func("a"), 0)
    testlib.check("Alle verschieden -> n-1 Schnitte", func("abcd"), 3)
    testlib.check("aa -> 0 Schnitte", func("aa"), 0)
    testlib.check("abab -> 1 Schnitt", func("abab"), 1)
    testlib.check("aabc -> 2 Schnitte", func("aabc"), 2)
    testlib.check("Komplettes Palindrom", func("aabaa"), 0)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

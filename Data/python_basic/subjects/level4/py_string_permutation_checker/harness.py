#!/usr/bin/env python3
"""Harness: py_string_permutation_checker (Rank 03, Level 4)

    def string_permutation_checker(s1: str, s2: str) -> bool:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_string_permutation_checker'
FUNC_NAMES = ['string_permutation_checker', 'py_string_permutation_checker']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('string_permutation_checker("abc", "bca")', 'True'),
    ('string_permutation_checker("abc", "def")', 'False'),
    ('string_permutation_checker("listen", "silent")', 'True'),
    ('string_permutation_checker("hello", "bello")', 'False'),
    ('string_permutation_checker("", "")', 'True'),
    ('string_permutation_checker("a", "")', 'False'),
    ('string_permutation_checker("Abc", "abc")', 'False'),
    ('string_permutation_checker("a gentleman","elegant man")', 'True'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Groß-/Kleinschreibung zählt", func("ABC", "abc"), False)
    testlib.check("Leerzeichen zählen als Zeichen", func("a b", "ab"), False)
    testlib.check("Satzzeichen zählen", func("ab", "ba!"), False)
    testlib.check("Einzelbuchstabe", func("a", "a"), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

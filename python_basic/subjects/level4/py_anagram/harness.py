#!/usr/bin/env python3
"""Harness: py_anagram (Rank 03, Level 4)

    def anagram(s1: str, s2: str) -> bool:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_anagram'
FUNC_NAMES = ['anagram', 'py_anagram']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('anagram("listen", "silent")', 'True'),
    ('anagram("Triangle", "Integral")', 'True'),
    ('anagram("Dormitory", "Dirty Room")', 'True'),
    ('anagram("hello", "world")', 'False'),
    ('anagram("", "")', 'True'),
    ('anagram("abc", "abcc")', 'False'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Satzzeichen zählen als Zeichen", func("ab", "a-b"), False)
    testlib.check("Verschiedene Buchstaben", func("abc", "abd"), False)
    testlib.check("Gemischte Groß-/Kleinschreibung", func("AABB", "abab"), True)
    testlib.check("Beide leer", func("", ""), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

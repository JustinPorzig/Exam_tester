#!/usr/bin/env python3
"""Harness: py_cryptic_sorter (Rank 03, Level 1)

    def cryptic_sorter(strings: list[str]) -> list[str]:

The function should return the sorted list.

Your function must handle:
  - Empty strings and empty lists
  - Mixed case strings (treat as lowercase for sorting)
  - Special characters (ignore for vowel counting)

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_cryptic_sorter'
FUNC_NAMES = ['cryptic_sorter', 'py_cryptic_sorter']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('cryptic_sorter(["apple","cat","banana","dog","elephant"])', '["cat","dog","apple","banana","elephant"]'),
    ('cryptic_sorter(["aaa","bbb","AAA","BBB"])', '["aaa", "AAA", "bbb", "BBB"]'),
    ('cryptic_sorter(["hello","world","hi","test"])', '["hi","test","hello","world"]'),
    ('cryptic_sorter([])', '[]'),
    ('cryptic_sorter([""])', '[""]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Stabilität bei gleichen Schlüsseln", func(["Bb", "bB"]), ["Bb", "bB"])
    testlib.check("Leerstrings zuerst", func(["", "a"]), ["", "a"])
    testlib.check("Länge zuerst, dann Lexiko.", func(["ABC", "abd", "ab"]), ["ab", "ABC", "abd"])
    testlib.check("Sonderzeichen zählen nicht als Vokale", func(["a!", "b", "aa"]), ["b", "a!", "aa"])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

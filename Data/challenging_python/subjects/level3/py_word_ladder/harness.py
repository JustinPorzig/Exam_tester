#!/usr/bin/env python3
"""Harness: py_word_ladder (Rank 05, Level 3)

def word_ladder(start: str, end: str, sentence: list[str]) -> int:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_word_ladder'
FUNC_NAMES = ['word_ladder', 'py_word_ladder']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('word_ladder("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])', '5'),
    ('word_ladder("hit", "cog", ["hot", "dot", "dog", "lot", "log"])', '0'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'word_ladder': func}, sort_lists=False)
    testlib.check("hot→dot (2 Wörter)", func("hot", "dot", ["hot", "dot", "dog"]), 2)
    testlib.check("endwort fehlt → 0", func("a", "c", ["b"]), 0)
    testlib.check("leere liste → 0", func("hit", "cog", []), 0)
    testlib.check("hit→cog minimal", func("hit", "cog", ["hot", "dot", "dog", "cog"]), 5)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: py_compress_decompress (Rank 05, Level 1)

def compress(s: str) -> str:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_compress_decompress'
FUNC_NAMES_A = ['compress', 'compress_string']
FUNC_NAMES_B = ['decompress', 'decompress_string']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('compress("aabcccccaaa")', '"a2bc5a3"'),
    ('decompress("a2bc5a3")', '"aabcccccaaa"'),
    ('compress("")', '""'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    fc = testlib.resolve_func(mod, *FUNC_NAMES_A)
    fd = testlib.resolve_func(mod, *FUNC_NAMES_B)
    testlib.run_examples_ns(EXAMPLES, {'compress': fc, 'decompress': fd}, sort_lists=False)
    testlib.check("compress aaa", fc("aaa"), "a3")
    testlib.check("compress abc (keine Läufe)", fc("abc"), "abc")
    testlib.check("compress aaabb", fc("aaabb"), "a3b2")
    testlib.check("decompress a3b2", fd("a3b2"), "aaabb")
    testlib.check("decompress abc (ohne Zahlen)", fd("abc"), "abc")
    testlib.check("decompress a12b (mehrstellig)", fd("a12b"), "a" * 12 + "b")
    testlib.check("roundtrip", fd(fc("aabbbaaa")), "aabbbaaa")
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

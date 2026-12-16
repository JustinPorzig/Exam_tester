#!/usr/bin/env python3
"""Harness: py_nebular_compressor (Rank 05, Level 1)

def py_nebular_compressor(action: str, data: str) -> str:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_nebular_compressor'
FUNC_NAMES = ['py_nebular_compressor', 'nebular_compressor']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('py_nebular_compressor("compress", "abc")', '"abc"'),
    ('py_nebular_compressor("compress", "aabcccccaaa")', '"a2bc5a3"'),
    ('py_nebular_compressor("compress", "aaaaaaaaaaaaa")', '"a9a4"'),
    ('py_nebular_compressor("decompress", "a2bc5a3")', '"aabcccccaaa"'),
    ('py_nebular_compressor("decompress", "a9a4")', '"aaaaaaaaaaaaa"'),
    ('py_nebular_compressor("compress", "")', '""'),
    ('py_nebular_compressor("decompress", "")', '""'),
    ('py_nebular_compressor("invalid", "abc")', '"Error"'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'py_nebular_compressor': func}, sort_lists=False)
    testlib.check("compress aaaa", func("compress", "aaaa"), "a4")
    testlib.check("compress aabb", func("compress", "aabb"), "a2b2")
    testlib.check("decompress a4", func("decompress", "a4"), "aaaa")
    testlib.check("decompress a2b2", func("decompress", "a2b2"), "aabb")
    testlib.check("roundtrip 13 a", func("decompress", func("compress", "a" * 13)), "a" * 13)
    testlib.check("leere action → Error", func("", "abc"), "Error")
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

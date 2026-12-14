#!/usr/bin/env python3
"""Harness: py_whisper_cipher (Rank 03, Level 6)

    def whisper_cipher(text: str, shift: int) -> str:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_whisper_cipher'
FUNC_NAMES = ['whisper_cipher', 'py_whisper_cipher']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('whisper_cipher("hello", 3)', '"khoor"'),
    ('whisper_cipher("Hello World!", 1)', '"Ifmmp Xpsme!"'),
    ('whisper_cipher("xyz", 3)', '"abc"'),
    ('whisper_cipher("ABC123def", 5)', '"FGH123ijk"'),
    ('whisper_cipher("", 10)', '""'),
    ('whisper_cipher("abc", -3)', '"xyz"'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Shift 0", func("abc", 0), "abc")
    testlib.check("Shift 26 = Identität", func("abc", 26), "abc")
    testlib.check("Shift > 26", func("abc", 27), "bcd")
    testlib.check("Stark negativer Shift", func("abc", -29), "xyz")
    testlib.check("ROT13", func("Hello, World!", 13), "Uryyb, Jbeyq!")
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

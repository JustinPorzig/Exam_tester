#!/usr/bin/env python3
"""Harness: py_string_sculptor (Rank 03, Level 5)

    def string_sculptor(text: str) -> str:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_string_sculptor'
FUNC_NAMES = ['string_sculptor', 'py_string_sculptor']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('string_sculptor("hello")', '"hElLo"'),
    ('string_sculptor("Hello World")', '"hElLo WoRlD"'),
    ('string_sculptor("   hello   ")', '"   hElLo   "'),
    ('string_sculptor("abc123def")', '"aBc123DeF"'),
    ('string_sculptor("Python3.9!")', '"pYtHoN3.9!"'),
    ('string_sculptor("")', '""'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Nur Nicht-Buchstaben unverändert", func("123!"), "123!")
    testlib.check("Führende Nicht-Buchstaben verschieben nicht", func("  AB"), "  aB")
    testlib.check("Interpolierte Satzzeichen", func("!a!b!"), "!a!B!")
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

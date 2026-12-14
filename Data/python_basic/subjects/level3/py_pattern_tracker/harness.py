#!/usr/bin/env python3
"""Harness: py_pattern_tracker (Rank 03, Level 3)

    def pattern_tracker(text: str) -> int:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_pattern_tracker'
FUNC_NAMES = ['pattern_tracker', 'py_pattern_tracker']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('pattern_tracker("123")', '2'),
    ('pattern_tracker("12a34")', '2'),
    ('pattern_tracker("987654321")', '0'),
    ('pattern_tracker("01234567")', '7'),
    ('pattern_tracker("abc")', '0'),
    ('pattern_tracker("1a2b3c4")', '0'),
    ('pattern_tracker("112233")', '2'),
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
    testlib.check("Einzelne Ziffer", func("9"), 0)
    testlib.check("01 gilt als Muster", func("01"), 1)
    testlib.check("90 ist ungültig", func("90"), 0)
    testlib.check("Nicht benachbart zählt nicht", func("1 2"), 0)
    testlib.check("Lange Kette", func("789"), 2)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: py_number_base_converter (Rank 03, Level 3)

    def number_base_converter(number: str, from_base: int, to_base: int) -> str:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_number_base_converter'
FUNC_NAMES = ['number_base_converter', 'py_number_base_converter']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('number_base_converter("1010", 2, 10)', '"10"'),
    ('number_base_converter("FF", 16, 10)', '"255"'),
    ('number_base_converter("255", 10, 16)', '"FF"'),
    ('number_base_converter("123", 10, 2)', '"1111011"'),
    ('number_base_converter("Z", 36, 10)', '"35"'),
    ('number_base_converter("35", 10, 36)', '"Z"'),
    ('number_base_converter("123", 1, 10)', '"ERROR"'),
    ('number_base_converter("G", 16, 10)', '"ERROR"'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Null", func("0", 2, 10), "0")
    testlib.check("Führende Nullen", func("0011", 2, 10), "3")
    testlib.check("Basis-36-Grenze", func("zz", 36, 10), "1295")
    testlib.check("Ungültige Ziffer in Basis 2", func("9", 2, 10), "ERROR")
    testlib.check("Ziffer 2 in Basis 2", func("2", 2, 10), "ERROR")
    testlib.check("Ungültige Zielbasis 1", func("10", 2, 1), "ERROR")
    testlib.check("Ungültige Zielbasis 37", func("10", 2, 37), "ERROR")
    testlib.check("Rückkonvertierung", func("123", 10, 2), "1111011")
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

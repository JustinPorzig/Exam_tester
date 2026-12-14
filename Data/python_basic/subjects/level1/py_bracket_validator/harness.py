#!/usr/bin/env python3
"""Harness: py_bracket_validator (Rank 03, Level 1)

    def bracket_validator(s: str) -> bool:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_bracket_validator'
FUNC_NAMES = ['bracket_validator', 'py_bracket_validator']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('bracket_validator("()")', 'True'),
    ('bracket_validator("()[]{}")', 'True'),
    ('bracket_validator("(]")', 'False'),
    ('bracket_validator("([)]")', 'False'),
    ('bracket_validator("{[]}")', 'True'),
    ('bracket_validator("hello(world)")', 'True'),
    ('bracket_validator("((())")', 'False'),
    ('bracket_validator("")', 'True'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("einzelne schließende Klammer", func(")"), False)
    testlib.check("einzelne öffnende Klammer", func("("), False)
    testlib.check("gemischte Schachtelung", func("{[()]}"), True)
    testlib.check("Geschachtelt korrekt", func("(())"), True)
    testlib.check("Text mit Klammern", func("a(b)c[d]{e}"), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Harness: py_echo_validator (Rank 03, Level 2)

    def echo_validator(text: str) -> bool:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_echo_validator'
FUNC_NAMES = ['echo_validator', 'py_echo_validator']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('echo_validator("racecar")', 'True'),
    ('echo_validator("A man a plan a canal Panama")', 'True'),
    ('echo_validator("race a car")', 'False'),
    ('echo_validator("Was it a car or a cat I saw")', 'True'),
    ('echo_validator("hello")', 'False'),
    ('echo_validator("Madam Im Adam")', 'True'),
    ('echo_validator("madam")', 'True'),
    ('echo_validator("Able was I ere I saw Elba")', 'True'),
    ('echo_validator("")', 'False'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Einzelbuchstabe ist Palindrom", func("x"), True)
    testlib.check("Zwei verschiedene Buchstaben", func("ab"), False)
    testlib.check("Palindrom mit Satzzeichen", func("Able was I, ere I saw Elba!"), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

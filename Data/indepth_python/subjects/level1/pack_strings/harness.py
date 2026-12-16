#!/usr/bin/env python3
"""Harness: pack_strings (Rank 06, Level 1)

def pack(strs: list[str]) -> str:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'pack_strings'
FUNC_NAMES_A = ['pack', 'pack_strings']
FUNC_NAMES_B = ['unpack', 'unpack_strings']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('unpack(pack(["hello", "world"]))', '["hello", "world"]'),
    ('unpack(pack([]))', '[]'),
    ('unpack(pack([""]))', '[""]'),
    ('unpack(pack(["42", "exam#net", "level:6"]))', '["42", "exam#net", "level:6"]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    fc = testlib.resolve_func(mod, *FUNC_NAMES_A)
    fd = testlib.resolve_func(mod, *FUNC_NAMES_B)
    testlib.run_examples_ns(EXAMPLES, {'pack': fc, 'unpack': fd}, sort_lists=False)
    testlib.check("pack gibt str zurück", isinstance(fc(["a"]), str), True)
    testlib.check("roundtrip leere strings", fd(fc(["", "", ""])), ["", "", ""])
    testlib.check("roundtrip lang", fd(fc(["x" * 1000, "", "y" * 7])), ["x" * 1000, "", "y" * 7])
    testlib.check("roundtrip unicode", fd(fc(["héllo", "wörld", "42"])), ["héllo", "wörld", "42"])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

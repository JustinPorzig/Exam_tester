#!/usr/bin/env python3
"""Harness: prefix_dictionary (Rank 06, Level 1)

class PrefixDictionary:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'prefix_dictionary'
FUNC_NAMES = ['PrefixDictionary', 'prefix_dictionary']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('d = PrefixDictionary(); d.insert("apple"); d.search("apple")', 'True'),
    ('d = PrefixDictionary(); d.insert("apple"); d.search("app")', 'False'),
    ('d = PrefixDictionary(); d.insert("apple"); d.starts_with("app")', 'True'),
    ('d = PrefixDictionary(); d.insert("apple"); d.insert("app"); d.search("app")', 'True'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    cls = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'PrefixDictionary': cls}, sort_lists=False)
    d0 = cls()
    testlib.check("leer: search → False", d0.search("x"), False)
    testlib.check("leer: starts_with → False", d0.starts_with("x"), False)
    d = cls()
    for w in ("car", "cart", "cartoon"):
        d.insert(w)
    testlib.check("search exaktes wort", d.search("cart"), True)
    testlib.check("search kein wort → False", d.search("ca"), False)
    testlib.check("starts_with präfix", d.starts_with("car"), True)
    testlib.check("starts_with unbekannt → False", d.starts_with("zz"), False)
    d.insert("car")
    testlib.check("doppeltes insert", d.search("car"), True)
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

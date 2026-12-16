#!/usr/bin/env python3
"""Harness: trie_autocomplete (Rank 06, Level 1)

def trie_autocomplete(words: list[str], prefix: str) -> list[str]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'trie_autocomplete'
FUNC_NAMES = ['trie_autocomplete']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('trie_autocomplete(["apple", "app", "apricot", "banana"], "app")', '["app", "apple"]'),
    ('trie_autocomplete(["apple", "app", "apricot", "banana"], "ban")', '["banana"]'),
    ('trie_autocomplete(["hello", "world", "help", "heap"], "he")', '["heap", "hello", "help"]'),
    ('trie_autocomplete(["test"], "xyz")', '[]'),
    ('trie_autocomplete(["cat", "car", "card", "care"], "car")', '["car", "card", "care"]'),
    ('trie_autocomplete([], "test")', '[]'),
    ('trie_autocomplete(["a", "ab", "abc"], "")', '["a", "ab", "abc"]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'trie_autocomplete': func}, sort_lists=True)
    testlib.check("kein match → []", func(["abc"], "xyz"), [])
    testlib.check("leere wörterliste → []", func([], "a"), [])
    testlib.check("präfix aab", func(["aaa", "aab", "aaba"], "aab"), ["aab", "aaba"])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

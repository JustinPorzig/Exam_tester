#!/usr/bin/env python3
"""Harness: py_package_dependency_resolver (Rank 04, Level 3)

    def package_dependency_resolver(packages: dict[str, list[str]]) -> list[str]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_package_dependency_resolver'
FUNC_NAMES = ['package_dependency_resolver', 'py_package_dependency_resolver']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('package_dependency_resolver({"app": ["database"], "database": ["driver"], "driver": []})', '["driver", "database", "app"]'),
    ('package_dependency_resolver({"A": [], "B": ["A"], "C": ["A", "B"]})', '["A", "B", "C"]'),
    ('package_dependency_resolver({})', '[]'),
    ('package_dependency_resolver({"X": ["Y"], "Y": ["X"]})', '[]'),
    ('package_dependency_resolver({"web": [], "api": [], "frontend": ["web"], "backend": ["api"]})', '["api", "web", "backend", "frontend"]'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples(func, FUNC_NAMES[0], EXAMPLES)
    # --- zusätzliche Fälle (handgeprüft gegen den Auftrag) ---
    testlib.check("Selbstabhängigkeit -> Zyklus", func({"X": ["X"]}), [])
    testlib.check("Fehlende Abhängigkeit ignorieren", func({"a": ["ghost"]}), ["a"])
    testlib.check("Leeres Dictionary", func({}), [])
    testlib.check("Diamant", func({"d": ["b", "c"], "b": ["a"], "c": ["a"], "a": []}), ["a", "b", "c", "d"])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

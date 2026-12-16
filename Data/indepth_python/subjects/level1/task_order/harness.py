#!/usr/bin/env python3
"""Harness: task_order (Rank 06, Level 1)

    def task_order(n: int, prereqs: list[list[int]]) -> list[int]:

Jede gültige topologische Reihenfolge wird akzeptiert (der Auftrag fixiert
keine eindeutige Reihenfolge); Zyklus → [].

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'task_order'
FUNC_NAMES = ['task_order']


def is_valid_order(order, n, prereqs):
    """True genau dann, wenn order eine gültige topologische Reihenfolge ist:
    alle Aufgaben exakt einmal und zu jedem Präfix-Paar [a, b] (a benötigt b)
    steht b vor a."""
    if not isinstance(order, list) or len(order) != n:
        return False
    if sorted(order) != list(range(n)):
        return False
    pos = {v: i for i, v in enumerate(order)}
    return all(pos[a] > pos[b] for a, b in prereqs)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    # --- Auftrag: Zyklus → [] ---
    testlib.check("Zyklus → []", func(2, [[0, 1], [1, 0]]), [])
    # --- Auftrags-Beispiele: jede gültige topologische Reihenfolge ---
    testlib.check("2 Aufgaben, 1 Präfix",
                  is_valid_order(func(2, [[1, 0]]), 2, [[1, 0]]), True)
    testlib.check("Diamant",
                  is_valid_order(func(4, [[1, 0], [2, 0], [3, 1], [3, 2]]), 4,
                                 [[1, 0], [2, 0], [3, 1], [3, 2]]), True)
    testlib.check("3 Aufgaben ohne Präfix", is_valid_order(func(3, []), 3, []), True)
    # --- zusätzliche Fälle (handgeprüft) ---
    testlib.check("Kette",
                  is_valid_order(func(4, [[1, 0], [2, 1], [3, 2]]), 4,
                                 [[1, 0], [2, 1], [3, 2]]), True)
    testlib.check("n=0 → []", func(0, []), [])
    testlib.check("unabhängige Paare",
                  is_valid_order(func(5, [[4, 0], [3, 1]]), 5, [[4, 0], [3, 1]]), True)
    testlib.check("self-loop → Zyklus → []", func(2, [[0, 0], [1, 0]]), [])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

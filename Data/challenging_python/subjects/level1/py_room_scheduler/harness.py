#!/usr/bin/env python3
"""Harness: py_room_scheduler (Rank 05, Level 1)

def py_room_scheduler(meetings: list[list[int]]) -> dict[str, Any]:

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'py_room_scheduler'
FUNC_NAMES = ['py_room_scheduler', 'room_scheduler']

# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---
EXAMPLES = [
    ('py_room_scheduler([[0, 30], [5, 10], [15, 20]])', '{"rooms_needed": 2, "room_assignments": {0: [[0, 30]], 1: [[5, 10], [15, 20]]}}'),
    ('py_room_scheduler([])', '{"rooms_needed": 0, "room_assignments": {}}'),
]


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    testlib.run_examples_ns(EXAMPLES, {'py_room_scheduler': func}, sort_lists=False)
    testlib.check("eine Sitzung", func([[5, 10]]), {"rooms_needed": 1, "room_assignments": {0: [[5, 10]]}})
    testlib.check("alle überlappen → 3 rooms", func([[0, 5], [1, 5], [2, 6]])["rooms_needed"], 3)
    testlib.check("angrenzende Intervalle teilen sich room", func([[0, 5], [5, 10]]), {"rooms_needed": 1, "room_assignments": {0: [[0, 5], [5, 10]]}})
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()

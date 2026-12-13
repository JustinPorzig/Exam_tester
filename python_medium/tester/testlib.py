#!/usr/bin/env python3
"""Testlib für die Exam-Harnesses (42exam.net Python-Pools, Rank 03/04).

Jeder Harness wird als `python3 harness.py <kandidat.py>` aufgerufen und
beendet mit Exit-Code 0 (alle Tests bestanden) bzw. 1 (Fehler). Der Harness
lädt die Kandidaten-Datei dynamisch, löst die zu testende Funktion auf
(Namensvariante mit oder ohne py_-Präfix) und prüft:
  1. die Beispiele des Auftrags (EXAMPLES-Tabelle im Harness),
  2. handgeprüfte Edge-Fälle (zusätzlicher Block im Harness).
"""
import importlib.util
import os
import sys

_passed = 0
_failed = 0


def load_candidate(path):
    """Lädt die Kandidaten-Datei dynamisch als Modul."""
    path = os.path.abspath(path)
    spec = importlib.util.spec_from_file_location("candidate_under_test", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Kann Kandidaten nicht laden: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def resolve_func(mod, *names):
    """Findet die gesuchte Funktion im Kandidaten-Modul (Namensvarianten)."""
    for n in names:
        f = getattr(mod, n, None)
        if callable(f):
            return f
    sys.stderr.write(
        f"FEHLER: Keine der Funktionen {list(names)} im Kandidaten-Modul gefunden.\n")
    sys.exit(1)


def check(desc, got, expected):
    """Vergleicht Ergebnis mit Erwartung – strikt: Wert UND Typ."""
    global _passed, _failed
    ok = False
    try:
        ok = (got == expected) and (type(got) is type(expected))
    except Exception:
        ok = False
    if ok:
        _passed += 1
        print(f"  ok   : {desc}")
    else:
        _failed += 1
        print(f"  FAIL : {desc}")
        print(f"         erwartet: {expected!r}")
        print(f"         erhalten: {got!r}")


def fail(desc):
    """Verzeichnet einen Fehler (z. B. Exception während eines Tests)."""
    global _failed
    _failed += 1
    print(f"  FAIL : {desc}")


def run_examples(func, func_name, examples):
    """Führt die Auftrags-Beispiele aus: eval(input) gegen eval(output)."""
    ns = {func_name: func, "__builtins__": __builtins__}
    for expr, expected in examples:
        try:
            got = eval(expr, ns)
        except Exception as e:
            fail(f"{expr}  ->  {type(e).__name__}: {e}")
            continue
        try:
            exp_val = eval(expected, {"__builtins__": {}})
        except Exception:
            exp_val = expected
        check(expr, got, exp_val)


def report(name):
    """Gibt die Zusammenfassung aus und beendet mit passendem Exit-Code."""
    total = _passed + _failed
    if _failed == 0:
        print(f"PASS: {name}  ({total} Tests ok)")
        sys.exit(0)
    print(f"FAIL: {name}  ({_passed}/{total} Tests ok, {_failed} Fehler)")
    sys.exit(1)
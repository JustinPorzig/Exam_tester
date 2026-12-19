#!/usr/bin/env python3
"""Testlib für die Exam-Harnesses (42exam.net Python-Pools, Rank 03–06).

Jeder Harness wird als `python3 harness.py <kandidat.py>` aufgerufen und
beendet mit Exit-Code 0 (alle Tests bestanden) bzw. 1 (Fehler). Der Harness
lädt die Kandidaten-Datei dynamisch, löst die zu testende Funktion auf
(Namensvariante mit oder ohne py_-Präfix) und prüft:
  1. die Beispiele des Auftrags (EXAMPLES-Tabelle im Harness),
  2. handgeprüfte Edge-Fälle (zusätzlicher Block im Harness).

Jeder Fehlschlag gibt zusätzlich eine "[REASON] <token>"-Zeile aus: ein
stabiles, maschinelles Fehler-Vokabular fürs Ereignis-Log (das tools/
error_report.py aggregiert). Gleiches Vokabular wie tester/testlib.h.
"""
import importlib.util
import os
import sys

_passed = 0
_failed = 0
# UI-Sprache der Meldungen: EXAM_LANG=en (case-insensitive, beginnt mit 'e') → Englisch.
_LANG_EN = (os.environ.get("EXAM_LANG") or "").strip().lower().startswith("e")


def load_candidate(path):
    """Lädt die Kandidaten-Datei dynamisch als Modul."""
    path = os.path.abspath(path)
    spec = importlib.util.spec_from_file_location("candidate_under_test", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(
            f"Cannot load candidate file: {path}" if _LANG_EN
            else f"Kann Kandidaten nicht laden: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def resolve_func(mod, *names):
    """Findet die gesuchte Funktion im Kandidaten-Modul (Namensvarianten)."""
    for n in names:
        f = getattr(mod, n, None)
        if callable(f):
            return f
    if _LANG_EN:
        sys.stderr.write(
            f"ERROR: none of the functions {list(names)} found in the candidate module.\n")
    else:
        sys.stderr.write(
            f"FEHLER: Keine der Funktionen {list(names)} im Kandidaten-Modul gefunden.\n")
    sys.exit(1)


def _classify(got, expected):
    """Klassifiziert den Unterschied zwischen got und expected als stabiles,
    maschinenlesbares Token. Wird als "[REASON] <token>"-Zeile ausgegeben →
    landet im Ereignis-Log (tools/error_report.py aggregiert). Gleiches
    Vokabular wie tester/testlib.h: type-mismatch, trailing-whitespace-only,
    missing-tail, extra-output, value-mismatch (plus "exception" für
    fail()). Tokens bleiben englisch, damit alle Suiten aggregierbar sind."""
    try:
        if type(got) is not type(expected):
            return "type-mismatch"
        if isinstance(got, str):
            if got.rstrip() == expected.rstrip():
                return "trailing-whitespace-only"
            if len(got) < len(expected) and got == expected[:len(got)]:
                return "missing-tail"
            if len(expected) < len(got) and expected == got[:len(expected)]:
                return "extra-output"
    except Exception:
        pass
    return "value-mismatch"


def check(desc, got, expected, sort_lists=False):
    """Vergleicht Ergebnis mit Erwartung – strikt: Wert UND Typ."""
    global _passed, _failed
    ok = False
    try:
        if sort_lists and isinstance(got, list) and isinstance(expected, list):
            ok = sorted(got) == sorted(expected)
        else:
            ok = (got == expected) and (type(got) is type(expected))
    except Exception:
        ok = False
    if ok:
        _passed += 1
        print(f"  ok   : {desc}")
    else:
        _failed += 1
        print(f"  FAIL : {desc}")
        print(f"         {'expected' if _LANG_EN else 'erwartet'}: {expected!r}")
        print(f"         {'got' if _LANG_EN else 'erhalten'}: {got!r}")
        print(f"  [REASON] {_classify(got, expected)}")


def fail(desc):
    """Verzeichnet einen Fehler (z. B. Exception während eines Tests)."""
    global _failed
    _failed += 1
    print(f"  FAIL : {desc}")
    print("  [REASON] exception")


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


def run_examples_ns(examples, ns, sort_lists=False):
    """Führt Auftrags-Beispiele mit benutzerdefiniertem Namensraum aus
    (mehrere Funktionen oder Klassen). Beispiele mit ';' (Zuweisungen, z. B.
    Klassentests) werden zeilenweise exec't, der letzte Teil per eval.
    sort_lists=True vergleicht Listen ordnungsunabhängig."""
    ns = dict(ns)
    ns.setdefault("__builtins__", __builtins__)
    for expr, expected in examples:
        got = None
        try:
            got = eval(expr, ns)
        except SyntaxError:
            stmts = [s.strip() for s in expr.split(";") if s.strip()]
            try:
                for s in stmts[:-1]:
                    exec(s, ns)
                got = eval(stmts[-1], ns)
            except Exception as e:
                fail(f"{expr}  ->  {type(e).__name__}: {e}")
                continue
        except Exception as e:
            fail(f"{expr}  ->  {type(e).__name__}: {e}")
            continue
        try:
            exp_val = eval(expected, {"__builtins__": {}})
        except Exception:
            exp_val = expected
        check(expr, got, exp_val, sort_lists=sort_lists)



def report(name):
    """Gibt die Zusammenfassung aus und beendet mit passendem Exit-Code."""
    total = _passed + _failed
    if _failed == 0:
        print(f"PASS: {name}  ({total} {'tests ok' if _LANG_EN else 'Tests ok'})")
        sys.exit(0)
    print(f"FAIL: {name}  ({_passed}/{total} {'tests ok' if _LANG_EN else 'Tests ok'},"
          f" {_failed} {'errors' if _LANG_EN else 'Fehler'})")
    sys.exit(1)
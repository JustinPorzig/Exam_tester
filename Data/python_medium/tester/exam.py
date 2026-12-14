#!/usr/bin/env python3
"""
Rank-0x Exam-Controller (42exam.net Python-Pool)
=================================================
Spiegelt tester/exam.c der C-Prüfungsumgebung:
  - N Level, pro Level genau 1 zufällig gewählte Frage (aus dem Pool)
  - All-or-Nothing pro Frage, stets TOTAL_POINTS=100 Punkte gesamt
  - Unendlich viele Versuche pro Level; Weitergang nur bei RICHTIG
  - Gesamttimer (SIGALRM) + Zeitcheck pro Level
  - state/exam.state (identisches Format wie die C-Version)
  - state/result_<stamp>.txt

Ablauf pro Level: Aufgabe wird angezeigt, der Kandidat schreibt Code in
seinem Workspace <WORK_ROOT>/<level>/<subject>/, ENTER bewertet – bei FALSCH
unbegrenzt erneut versuchen (erst bei RICHTIG Weitergang), 'q' bricht ab.

WORK_ROOT (Ablage für Kandidaten-Code) kommt aus EXAM_WORK_ROOT – start.sh
setzt <repo>/WORK/<exam>; Fallback ohne Env: <root>/state/work.

Env: EXAM_LANG=de|en (strikt; ungültig -> Warnung + Default en),
     EXAM_TIME=<sek> (Default 10800),
     EXAM_GRADE_TIMEOUT=<sek> (Timeout je Harness-Lauf, Default 120),
     EXAM_FORCE_LEVEL1..N=<subject-name> (Üben/Debuggen; nur wenn vorhanden),
     EXAM_CLEAR_SCREEN=0 (aus),
     NO_COLOR (Farben aus),
     EXAM_WORK_ROOT=<dir> (Ablage für Kandidaten-Code; Override).
"""
import glob
import os
import random
import shutil
import signal
import subprocess
import sys
import time

TOTAL_POINTS = 100  # Die Gesamtpunktzahl ist IMMER 100 – egal wie viele Level


def level_points(num_levels):
    """Verteilt TOTAL_POINTS ganzzahlig auf die Level (Reste zuerst)."""
    base, rem = divmod(TOTAL_POINTS, num_levels)
    return [base + (1 if i < rem else 0) for i in range(num_levels)]
DEFAULT_TIME = 10800

g_root = ""
g_work_root = ""  # Ablage für Kandidaten-Code (EXAM_WORK_ROOT) – in main() gesetzt
g_limit = DEFAULT_TIME
g_start = 0
g_score = 0
g_time_up = False
g_lang_en = False  # UI-Sprache (Englisch) – wird in main() aus EXAM_LANG gesetzt
g_color = False    # Farben nur bei echtem TTY und ohne NO_COLOR
g_clear = False    # Screen vor jedem Level (ab Level 2) leeren
g_grade_timeout = 120  # Sekunden pro Harness-Lauf (Env EXAM_GRADE_TIMEOUT)


def tr(de, en):
    """Wählt einen UI-Text zur Laufzeit: Deutsch oder Englisch."""
    return en if g_lang_en else de


def green(s):
    """Grün einfärben (wirkt nur wenn g_color)."""
    return f"\033[32m{s}\033[0m" if g_color else s


def red(s):
    """Rot einfärben (wirkt nur wenn g_color)."""
    return f"\033[31m{s}\033[0m" if g_color else s


def clear_screen():
    """Screen leeren (wirkt nur wenn g_clear)."""
    if g_clear:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()


def on_alarm(signum, frame):
    global g_time_up
    g_time_up = True


def time_left():
    return g_start + g_limit - int(time.time())


def fmt_left():
    t = max(0, time_left())
    return f"{t // 3600:02d}:{(t % 3600) // 60:02d}:{t % 60:02d}"


def write_state(levels_done, current):
    os.makedirs(os.path.join(g_root, "state"), exist_ok=True)
    path = os.path.join(g_root, "state", "exam.state")
    with open(path, "w") as f:
        f.write(f"{g_start}\n{g_limit}\n{g_score}\n{levels_done}\n{current}\n")


def list_subdirs(d):
    if not os.path.isdir(d):
        return []
    return sorted(e for e in os.listdir(d)
                  if os.path.isdir(os.path.join(d, e)))


def print_assignment(lang, ex_dir):
    path = os.path.join(ex_dir, f"assignment_{lang}.txt")
    if not os.path.isfile(path):
        print(tr(f"(Aufgabe nicht gefunden: {path})",
                 f"(Assignment not found: {path})"))
        return
    with open(path, encoding="utf-8") as f:
        sys.stdout.write(f.read())


def extract_prototype_py(assignment_path):
    """Erste Zeile des Aufgabentexts, die wie eine Funktionssignatur
    aussieht (beginnt mit 'def ') – Grundlage für den Auto-Prefill der
    Kandidaten-Datei (nur Funktionstyp)."""
    try:
        with open(assignment_path, encoding="utf-8") as f:
            for line in f:
                t = line.strip()
                if t.startswith("def "):
                    return t
    except OSError:
        pass
    return ""


def ensure_candidate_files(ws, manifest, proto=""):
    """Legt Kandidaten-Datei(en) aus dem Manifest an, falls nicht vorhanden.
    proto: wenn nicht leer, bekommt die erste neu angelegte Datei diese Zeile
    als Zeile 1 (Auto-Prefill des Funktionssignatur-Prototyps)."""
    if not os.path.isfile(manifest):
        return
    prefilled = False
    with open(manifest, encoding="utf-8") as f:
        for entry in f:
            entry = entry.strip()
            if not entry or "*" in entry:
                continue  # Platzhalter: Kandidat legt die Datei selbst an
            p = os.path.join(ws, entry)
            if not os.path.exists(p):
                if proto and not prefilled:
                    with open(p, "w", encoding="utf-8") as nf:
                        nf.write(proto + "\n")
                    prefilled = True
                else:
                    open(p, "w").close()


def primary_candidate(ex_dir, chosen):
    """Erste konkrete Datei aus dem candidate_file-Manifest."""
    manifest = os.path.join(ex_dir, "candidate_file")
    if os.path.isfile(manifest):
        with open(manifest, encoding="utf-8") as f:
            for entry in f:
                entry = entry.strip()
                if entry and "*" not in entry:
                    return entry
    return chosen + ".py"


def confirm_abort():
    """Sicherheitsabfrage bei 'q': True = abbrechen, False = weiter.
    Bei EOF (Ctrl-D) wird abgebrochen.
    """
    print(tr("\n  Wirklich abbrechen? Alle verbleibenden Fragen = 0 Punkte. [j/N]: ",
             "\n  Really abort? All remaining questions = 0 points. [y/N]: "),
          end="", flush=True)
    line = sys.stdin.readline()
    if line == "":
        return True
    return line.strip()[:1].lower() in ("j", "y")


def grade(ex_dir, ws, cand_path):
    """Führt den Harness gegen die Kandidaten-Datei aus; True = bestanden."""
    harness = os.path.join(ex_dir, "harness.py")
    cmd = [sys.executable, harness, cand_path]
    timeout_s = g_grade_timeout
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout_s)
        out = (r.stdout or "") + (r.stderr or "")
        if out.strip():
            print(out.rstrip())
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        print(tr(f">>> Bewertung-Timeout nach {timeout_s} Sekunden – 0 Punkte.",
                 f">>> Grading timeout after {timeout_s} seconds – 0 points."))
        return False


def banner(num_levels):
    print("\n============================================================")
    print("   RANK-0x – PYTHON EXAM  %s"
          % tr("(Prüfungsumgebung)", "(exam environment)"))
    print("============================================================")
    print("  %s" % tr("Regeln:", "Rules:"))
    print("   - %s" % tr("%d Level, pro Level genau 1 Frage (zufällig aus dem Pool)" % num_levels,
                         "%d levels, exactly 1 question per level (random from the pool)" % num_levels))
    print("   - %s" % tr("Die nächste Frage wird erst NACH der Bewertung freigegeben",
                         "The next question is unlocked only AFTER grading"))
    print("   - %s" % tr("Unendlich viele Versuche pro Level – erst bei RICHTIG weiter",
                         "Unlimited attempts per level – advance only on CORRECT"))
    print("   - %s" % tr("Gesamttimer: %d Sekunden für alle %d Fragen" % (g_limit, num_levels),
                         "Overall timer: %d seconds for all %d questions" % (g_limit, num_levels)))
    pts = level_points(num_levels)
    desc = str(pts[0]) if len(set(pts)) == 1 else "%d–%d" % (min(pts), max(pts))
    print("   - %s" % tr("%s Punkte pro Frage, %d gesamt – keine Teillösungen" % (desc, TOTAL_POINTS),
                         "%s points per question, %d total – no partial solutions" % (desc, TOTAL_POINTS)))
    print("============================================================\n")

def wipe_old_attempt(state_dir):
    """Beim Start eines neuen Durchgangs: alte Versuche löschen
    (zentrale Ablage g_work_root, Legacy-Pfad state/work,
    state/exam.state, state/result_*.txt)."""
    if g_work_root and os.path.isdir(g_work_root):
        shutil.rmtree(g_work_root)
    legacy = os.path.join(state_dir, "work")
    if os.path.isdir(legacy):
        shutil.rmtree(legacy)
    st = os.path.join(state_dir, "exam.state")
    if os.path.isfile(st):
        os.remove(st)
    n = 0
    for f in glob.glob(os.path.join(state_dir, "result_*.txt")):
        os.remove(f)
        n += 1
    print(tr("Alter Prüfungsstand gelöscht (neuer Durchgang): %s, "
             "state/exam.state, %d Result-Datei(en)." % (g_work_root or "-", n),
             "Old exam state wiped (new attempt): %s, "
             "state/exam.state, %d result file(s)." % (g_work_root or "-", n)))


def main():
    global g_root, g_limit, g_start, g_score, g_lang_en, g_color, g_clear
    global g_work_root
    g_root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))
    # Ablage für Kandidaten-Code: EXAM_WORK_ROOT (von start.sh auf
    # <repo>/WORK/<exam> gesetzt); Fallback ohne Env: <root>/state/work.
    g_work_root = (os.environ.get("EXAM_WORK_ROOT") or "").strip() or \
        os.path.join(g_root, "state", "work")
    # Strict: nur "de"/"en" (case-insensitive) werden akzeptiert; alles
    # andere ist ein Fehler -> Warnung + Default EN.
    _raw_lang = (os.environ.get("EXAM_LANG") or "").strip().lower()
    if _raw_lang == "":
        lang = "en"  # Default: Englisch
    elif _raw_lang == "de":
        lang = "de"
    elif _raw_lang == "en":
        lang = "en"
    else:
        print(f"EXAM_LANG='{_raw_lang}' ungültig/invalid (erwartet/expected: de|en) – Default EN.",
              file=sys.stderr)
        lang = "en"
    g_lang_en = (lang == "en")
    g_color = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    g_clear = sys.stdout.isatty() and os.environ.get("EXAM_CLEAR_SCREEN", "1") != "0"
    try:
        g_limit = int(os.environ.get("EXAM_TIME", str(DEFAULT_TIME)))
    except ValueError:
        g_limit = DEFAULT_TIME
    try:
        _gt = int(os.environ.get("EXAM_GRADE_TIMEOUT", "120"))
        if _gt > 0:
            g_grade_timeout = _gt
    except ValueError:
        pass
    g_score = 0
    os.makedirs(os.path.join(g_root, "state"), exist_ok=True)
    wipe_old_attempt(os.path.join(g_root, "state"))

    subj_root = os.path.join(g_root, "subjects")
    levels = sorted((e for e in list_subdirs(subj_root)
                     if e.startswith("level") and e[5:].isdigit()),
                    key=lambda e: int(e[5:]))
    if not levels:
        print(tr(f"Fehler: Keine Level unter {subj_root} gefunden.",
                 f"Error: No levels found under {subj_root}."),
              file=sys.stderr)
        return 1
    num_levels = len(levels)
    pts = level_points(num_levels)

    banner(num_levels)
    signal.signal(signal.SIGALRM, on_alarm)
    signal.alarm(g_limit)
    g_start = int(time.time())
    write_state(0, "START")

    level_results = ["-"] * num_levels
    levels_done = 0
    for i, level_name in enumerate(levels):
        if g_time_up or time_left() <= 0:
            print(tr("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.",
                    "\n⏰ Time's up – remaining questions: 0 points."))
            break
        if i > 0:
            clear_screen()
        level_dir = os.path.join(subj_root, level_name)
        names = list_subdirs(level_dir)
        if not names:
            print(tr(f"Keine Subjects in {level_dir} – Level übersprungen.",
                     f"No subjects in {level_dir} – level skipped."))
            continue

        force_var = f"EXAM_FORCE_LEVEL{level_name[5:]}"
        force = os.environ.get(force_var) or ""
        chosen = None
        if force:
            if os.path.isdir(os.path.join(level_dir, force)):
                chosen = force
            else:
                print(tr(f"Achtung: {force_var}='{force}' nicht gefunden – Zufall.",
                         f"Warning: {force_var}='{force}' not found – using random."))
        if chosen is None:
            chosen = random.choice(names)

        ex_dir = os.path.join(level_dir, chosen)
        print("\n============================================================")
        print("  " + tr(f"LEVEL {i + 1}/{num_levels} – Aufgabe: {chosen}"
                        f"   (verbleibende Zeit: {fmt_left()})",
                        f"LEVEL {i + 1}/{num_levels} – Question: {chosen}"
                        f"   (time left: {fmt_left()})"))
        print("============================================================\n")
        print_assignment(lang, ex_dir)

        ws = os.path.join(g_work_root, level_name, chosen)
        os.makedirs(ws, exist_ok=True)
        # Auto-Prefill: bei Funktionstyp den Prototyp aus dem Aufgabentext
        # in die erste Kandidaten-Datei schreiben (Programm: nicht).
        proto = ""
        try:
            with open(os.path.join(ex_dir, "type"), encoding="utf-8") as tf:
                subject_type = tf.read().strip()
        except OSError:
            subject_type = ""
        if subject_type == "function":
            proto = extract_prototype_py(
                os.path.join(ex_dir, f"assignment_{lang}.txt"))
            if not proto:
                proto = extract_prototype_py(
                    os.path.join(ex_dir, "assignment_en.txt"))
        ensure_candidate_files(ws, os.path.join(ex_dir, "candidate_file"),
                               proto)
        cand = primary_candidate(ex_dir, chosen)

        print("\n------------------------------------------------------------")
        print(tr(f"  📁 Schreibordner (fest): {g_work_root}",
                 f"  📁 Your folder (fixed): {g_work_root}"))
        print(tr(f"     aktuell: {ws}", f"     current: {ws}"))
        print(tr(f"     cd \"{g_work_root}\"   (pro Level Unterordner levelN/…)",
                 f"     cd \"{g_work_root}\"   (level subfolder levelN/… per level)"))
        print(tr(f"  Deine Datei(en)    : {cand}", f"  Your file(s)       : {cand}"))
        if proto:
            print(tr(f"  Prototyp vorbefüllt: {proto}",
                     f"  Prototype prefilled : {proto}"))
        cand_path = os.path.join(ws, cand)
        print("------------------------------------------------------------")
        print(tr(f"  → 2. Terminal:    vim \"{cand_path}\"",
                 f"  → 2nd terminal:   vim \"{cand_path}\""))
        print(tr(f"  → VS Code:        code \"{ws}\"",
                 f"  → VS Code:        code \"{ws}\""))
        print(tr("  Code schreiben, dann ENTER = bewerten.  'q'+ENTER = Abbruch.",
                 "  Write code, then ENTER = grade.  'q'+ENTER = quit."))
        print(tr("  Bei FALSCH: unbegrenzt erneut versuchen – erst bei RICHTIG",
                 "  On WRONG: unlimited retries – only on CORRECT"))
        print(tr("  geht es zum nächsten Level.",
                 "  do you advance to the next level."))
        abort_exam = False
        timeout_hit = False
        attempts = 0
        passed = False
        while True:
            if g_time_up or time_left() <= 0:
                print(tr("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.",
                        "\n⏰ Time's up – remaining questions: 0 points."))
                timeout_hit = True
                break
            print(f"[L{i + 1}/{num_levels} ⏱{fmt_left()}] >>> ", end="", flush=True)
            try:
                line = sys.stdin.readline()
            except KeyboardInterrupt:
                # Ctrl+C: Rückfrage statt sofortigem Abbruch
                if confirm_abort():
                    abort_exam = True
                    break
                continue
            if line == "":
                abort_exam = True
                break
            if line.strip().lower() == "q":
                if confirm_abort():
                    abort_exam = True
                    break
                continue
            try:
                passed = grade(ex_dir, ws, os.path.join(ws, cand))
            except KeyboardInterrupt:
                # Ctrl+C während der Bewertung: Rückfrage, dann.retry weiter
                if confirm_abort():
                    abort_exam = True
                    break
                continue
            attempts += 1
            pts_i = pts[i]
            if passed:
                g_score += pts_i
                levels_done += 1
                level_results[i] = f"{chosen}: {pts_i}/{pts_i} {tr('Punkte', 'points')}"
            write_state(levels_done, chosen)
            print(f"\n>>> {tr('Bewertung', 'Grading')}: "
                  f"{green(tr('RICHTIG ✓', 'CORRECT ✓')) if passed else red(tr('FALSCH ✗', 'WRONG ✗'))}"
                  f"  |  {tr('Versuch', 'Attempt')}: {attempts}"
                  f"  |  {tr('Gesamt', 'Total')}: {g_score}/{TOTAL_POINTS}"
                  f"  |  {tr('Zeit übrig', 'Time left')}: {fmt_left()}")
            if passed:
                break
            print(tr(">>> FALSCH – Code überarbeiten und ENTER für den nächsten",
                     ">>> WRONG – revise your code and press ENTER for the next"))
            print(tr("    Versuch drücken (unendlich viele Versuche pro Level).",
                     "    attempt (unlimited attempts per level)."))
        if abort_exam:
            print(tr("\nPrüfung abgebrochen. Verbleibende Fragen: 0 Punkte.",
                     "\nExam aborted. Remaining questions: 0 points."))
            break
        if timeout_hit:
            break

    # Ergebnis speichern
    stamp = time.strftime("%Y%m%d_%H%M%S")
    result_path = os.path.join(g_root, "state", f"result_{stamp}.txt")
    try:
        with open(result_path, "w", encoding="utf-8") as rf:
            rf.write(f"Python Exam – {tr('Ergebnis', 'Result')} {stamp}\n")
            for i, lr in enumerate(level_results):
                rf.write(f"  Level {i + 1}: {lr}\n")
            rf.write(tr(f"  GESAMT: {g_score}/{TOTAL_POINTS} Punkte\n",
                        f"  TOTAL: {g_score}/{TOTAL_POINTS} points\n"))
    except OSError:
        pass

    print("\n============================================================")
    print("  " + tr("PRÜFUNG BEENDET", "EXAM FINISHED"))
    for i, lr in enumerate(level_results):
        print(f"   Level {i + 1}: {lr}")
    print(tr(f"  GESAMT: {g_score}/{TOTAL_POINTS} Punkte",
             f"  TOTAL: {g_score}/{TOTAL_POINTS} points"))
    print(tr(f"  Ergebnis gespeichert in: {result_path}",
             f"  Result saved to: {result_path}"))
    print("============================================================")
    write_state(levels_done, tr("BEENDET", "FINISHED"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
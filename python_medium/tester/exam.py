#!/usr/bin/env python3
"""
Rank-0x Exam-Controller (42exam.net Python-Pool)
=================================================
Spiegelt tester/exam.c der C-Prüfungsumgebung:
  - N Level, pro Level genau 1 zufällig gewählte Frage (aus dem Pool)
  - All-or-Nothing pro Frage, stets TOTAL_POINTS=100 Punkte gesamt
  - Unendlich viele Versuche pro Level; Weitergang nur bei RICHTIG
  - Gesamttimer (SIGALRM) + Zeitcheck pro Level
  - state/exam.state (identisches Format wie die C-Version → Live-Timer)
  - state/result_<stamp>.txt

Ablauf pro Level: Aufgabe wird angezeigt, der Kandidat schreibt Code in
state/work/<level>/<subject>/, ENTER bewertet – bei FALSCH unbegrenzt erneut
versuchen (erst bei RICHTIG Weitergang), 'q' bricht ab.

Env: EXAM_LANG=de|en, EXAM_TIME=<sek> (Default 10800),
     EXAM_FORCE_LEVEL1..N=<subject-name> (Üben/Debuggen; nur wenn vorhanden).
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
g_limit = DEFAULT_TIME
g_start = 0
g_score = 0
g_time_up = False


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
        print(f"(Aufgabe nicht gefunden: {path})")
        return
    with open(path, encoding="utf-8") as f:
        sys.stdout.write(f.read())


def ensure_candidate_files(ws, manifest):
    """Legt Kandidaten-Datei(en) aus dem Manifest an, falls nicht vorhanden."""
    if not os.path.isfile(manifest):
        return
    with open(manifest, encoding="utf-8") as f:
        for entry in f:
            entry = entry.strip()
            if not entry or "*" in entry:
                continue  # Platzhalter: Kandidat legt die Datei selbst an
            p = os.path.join(ws, entry)
            if not os.path.exists(p):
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


def grade(ex_dir, ws, cand_path):
    """Führt den Harness gegen die Kandidaten-Datei aus; True = bestanden."""
    harness = os.path.join(ex_dir, "harness.py")
    cmd = [sys.executable, harness, cand_path]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        out = (r.stdout or "") + (r.stderr or "")
        if out.strip():
            print(out.rstrip())
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        print(">>> Timeout nach 300 Sekunden – 0 Punkte.")
        return False


def banner(num_levels):
    print("\n============================================================")
    print("   RANK-0x – PYTHON EXAM  (Prüfungsumgebung)")
    print("============================================================")
    print("  Regeln:")
    print("   - %d Level, pro Level genau 1 Frage (zufällig aus dem Pool)" % num_levels)
    print("   - Die nächste Frage wird erst NACH der Bewertung freigegeben")
    print("   - Unendlich viele Versuche pro Level – erst bei RICHTIG weiter")
    print("   - Gesamttimer: %d Sekunden für alle %d Fragen" % (g_limit, num_levels))
    pts = level_points(num_levels)
    desc = str(pts[0]) if len(set(pts)) == 1 else "%d–%d" % (min(pts), max(pts))
    print("   - %s Punkte pro Frage, %d gesamt – keine Teillösungen"
          % (desc, TOTAL_POINTS))
    print("============================================================\n")

def wipe_old_attempt(state_dir):
    """Beim Start eines neuen Durchgangs: alte Versuche löschen
    (state/work, state/exam.state, state/result_*.txt)."""
    work = os.path.join(state_dir, "work")
    if os.path.isdir(work):
        shutil.rmtree(work)
    st = os.path.join(state_dir, "exam.state")
    if os.path.isfile(st):
        os.remove(st)
    n = 0
    for f in glob.glob(os.path.join(state_dir, "result_*.txt")):
        os.remove(f)
        n += 1
    print("Alter Prüfungsstand gelöscht (neuer Durchgang): state/work, "
          "state/exam.state, %d Result-Datei(en)." % n)


def main():
    global g_root, g_limit, g_start, g_score
    g_root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))
    lang = os.environ.get("EXAM_LANG") or "de"
    try:
        g_limit = int(os.environ.get("EXAM_TIME", str(DEFAULT_TIME)))
    except ValueError:
        g_limit = DEFAULT_TIME
    g_score = 0
    os.makedirs(os.path.join(g_root, "state"), exist_ok=True)
    wipe_old_attempt(os.path.join(g_root, "state"))

    subj_root = os.path.join(g_root, "subjects")
    levels = sorted((e for e in list_subdirs(subj_root)
                     if e.startswith("level") and e[5:].isdigit()),
                    key=lambda e: int(e[5:]))
    if not levels:
        print(f"Fehler: Keine Level unter {subj_root} gefunden.", file=sys.stderr)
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
            print("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.")
            break
        level_dir = os.path.join(subj_root, level_name)
        names = list_subdirs(level_dir)
        if not names:
            print(f"Keine Subjects in {level_dir} – Level übersprungen.")
            continue

        force_var = f"EXAM_FORCE_LEVEL{level_name[5:]}"
        force = os.environ.get(force_var) or ""
        chosen = None
        if force:
            if os.path.isdir(os.path.join(level_dir, force)):
                chosen = force
            else:
                print(f"Achtung: {force_var}='{force}' nicht gefunden – Zufall.")
        if chosen is None:
            chosen = random.choice(names)

        ex_dir = os.path.join(level_dir, chosen)
        print("\n============================================================")
        print(f"  LEVEL {i + 1}/{num_levels} – Aufgabe: {chosen}"
              f"   (verbleibende Zeit: {fmt_left()})")
        print("============================================================\n")
        print_assignment(lang, ex_dir)

        ws = os.path.join(g_root, "state", "work", level_name, chosen)
        os.makedirs(ws, exist_ok=True)
        ensure_candidate_files(ws, os.path.join(ex_dir, "candidate_file"))
        cand = primary_candidate(ex_dir, chosen)

        print("\n------------------------------------------------------------")
        print(f"  Arbeitsverzeichnis : {ws}")
        print(f"  Deine Datei(en)    : {cand}")
        print("------------------------------------------------------------")
        print("  Code schreiben, dann ENTER = bewerten.  'q'+ENTER = Abbruch.")
        print("  Bei FALSCH: unbegrenzt erneut versuchen – erst bei RICHTIG")
        print("  geht es zum nächsten Level.")
        abort_exam = False
        timeout_hit = False
        attempts = 0
        passed = False
        while True:
            if g_time_up or time_left() <= 0:
                print("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.")
                timeout_hit = True
                break
            print(">>> ", end="", flush=True)
            line = sys.stdin.readline()
            if line == "" or line.strip().lower() == "q":
                abort_exam = True
                break
            passed = grade(ex_dir, ws, os.path.join(ws, cand))
            attempts += 1
            pts_i = pts[i]
            if passed:
                g_score += pts_i
                levels_done += 1
                level_results[i] = f"{chosen}: {pts_i}/{pts_i} Punkte"
            write_state(levels_done, chosen)
            print(f"\n>>> Bewertung: {'RICHTIG ✓' if passed else 'FALSCH ✗'}"
                  f"  |  Versuch: {attempts}"
                  f"  |  Gesamt: {g_score}/{TOTAL_POINTS}"
                  f"  |  Zeit übrig: {fmt_left()}")
            if passed:
                break
            print(">>> FALSCH – Code überarbeiten und ENTER für den nächsten")
            print("    Versuch drücken (unendlich viele Versuche pro Level).")
        if abort_exam:
            print("\nPrüfung abgebrochen. Verbleibende Fragen: 0 Punkte.")
            break
        if timeout_hit:
            break

    # Ergebnis speichern
    stamp = time.strftime("%Y%m%d_%H%M%S")
    result_path = os.path.join(g_root, "state", f"result_{stamp}.txt")
    try:
        with open(result_path, "w", encoding="utf-8") as rf:
            rf.write(f"Python Exam – Ergebnis {stamp}\n")
            for i, lr in enumerate(level_results):
                rf.write(f"  Level {i + 1}: {lr}\n")
            rf.write(f"  GESAMT: {g_score}/{TOTAL_POINTS} Punkte\n")
    except OSError:
        pass

    print("\n============================================================")
    print("  PRÜFUNG BEENDET")
    for i, lr in enumerate(level_results):
        print(f"   Level {i + 1}: {lr}")
    print(f"  GESAMT: {g_score}/{TOTAL_POINTS} Punkte")
    print(f"  Ergebnis gespeichert in: {result_path}")
    print("============================================================")
    write_state(levels_done, "BEENDET")
    return 0


if __name__ == "__main__":
    sys.exit(main())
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
     EXAM_FORCE_LEVEL1..N=<subject-name> (Üben/Debuggen; nur wenn vorhanden),
     EXAM_OPEN_EDITOR=1|0 (Editor-Automatik), EXAM_CLEAR_SCREEN=0 (aus),
     NO_COLOR (Farben aus).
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
g_lang_en = False  # UI-Sprache (Englisch) – wird in main() aus EXAM_LANG gesetzt
g_color = False    # Farben nur bei echtem TTY und ohne NO_COLOR
g_clear = False    # Screen vor jedem Level (ab Level 2) leeren
g_editor_want = -1  # -1 = noch nicht gefragt, 0/1 = gemerkte Antwort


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


def update_work_symlink(ws):
    """Legt/aktualisiert den festen Schreibordner-Symlink <root>/WORK → ws.

    Wird pro Level umgehängt; schlägt das Fehlen fehl, bleibt nur der
    angezeigte ws-Pfad – kein Abbruch.
    """
    link = os.path.join(g_root, "WORK")
    try:
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(ws, link)
    except OSError:
        pass


def pick_editor():
    """Editor-Reihenfolge: $EXAM_EDITOR > $VISUAL > $EDITOR > nano/vim/vi."""
    for var in ("EXAM_EDITOR", "VISUAL", "EDITOR"):
        v = os.environ.get(var, "").strip()
        if v:
            return v
    for name in ("nano", "vim", "vi"):
        if shutil.which(name):
            return name
    return None


def open_editor(target):
    """Öffnet den Editor blockierend für target.

    Der Gesamttimer läuft währenddessen weiter (bewusst: realistische
    Prüfungsbedingungen).
    """
    ed = pick_editor()
    if ed is None:
        print(tr(f"  (Hinweis: kein Editor gefunden – Code manuell in {target} schreiben.)",
                 f"  (Note: no editor found – please write the code manually in {target}.)"))
        return
    cmd = ["code", "--wait", target] if ed == "code" else [ed, target]
    try:
        subprocess.run(cmd)
    except OSError as e:
        print(tr(f"  (Editor '{ed}' nicht startbar: {e})",
                 f"  (Could not start editor '{ed}': {e})"))


def ask_editor_once(target):
    """Editor-Automatik: EXAM_OPEN_EDITOR=1 erzwingt, =0 schaltet ab;
    ohne Env wird einmal interaktiv gefragt (nur bei echtem TTY).
    Die Antwort gilt für alle Level einer Prüfung.
    """
    global g_editor_want
    env = os.environ.get("EXAM_OPEN_EDITOR", "")
    if env:
        g_editor_want = 0 if env.strip() == "0" else 1
    if g_editor_want < 0:
        if sys.stdin.isatty() and sys.stdout.isatty():
            print(tr("\n  Editor öffnen? [J/n]: ",
                    "\n  Open editor? [Y/n]: "), end="", flush=True)
            line = sys.stdin.readline()
            if line == "":
                g_editor_want = 0
            else:
                g_editor_want = 0 if line.strip()[:1].lower() == "n" else 1
        else:
            g_editor_want = 0
    if g_editor_want:
        open_editor(target)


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
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        out = (r.stdout or "") + (r.stderr or "")
        if out.strip():
            print(out.rstrip())
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        print(tr(">>> Timeout nach 300 Sekunden – 0 Punkte.",
                 ">>> Timeout after 300 seconds – 0 points."))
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
    print(tr("Alter Prüfungsstand gelöscht (neuer Durchgang): state/work, "
             "state/exam.state, %d Result-Datei(en)." % n,
             "Old exam state wiped (new attempt): state/work, "
             "state/exam.state, %d result file(s)." % n))


def main():
    global g_root, g_limit, g_start, g_score, g_lang_en, g_color, g_clear
    g_root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))
    # Auf exakt "en"/"de" normalisieren: case-insensitive, beginnt mit 'e' → Englisch
    # (sonst würde assignment_EN.txt gesucht und fände sich nie).
    _raw_lang = (os.environ.get("EXAM_LANG") or "").strip().lower()
    lang = "en" if _raw_lang.startswith("e") else "de"
    g_lang_en = (lang == "en")
    g_color = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    g_clear = sys.stdout.isatty() and os.environ.get("EXAM_CLEAR_SCREEN", "1") != "0"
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

        ws = os.path.join(g_root, "state", "work", level_name, chosen)
        os.makedirs(ws, exist_ok=True)
        ensure_candidate_files(ws, os.path.join(ex_dir, "candidate_file"))
        update_work_symlink(ws)
        cand = primary_candidate(ex_dir, chosen)
        work_link = os.path.join(g_root, "WORK")

        print("\n------------------------------------------------------------")
        print(tr(f"  📁 Schreibordner (fest): {work_link} → Level {i + 1}: {chosen}",
                 f"  📁 Your folder (fixed): {work_link} → Level {i + 1}: {chosen}"))
        print(tr(f"     aktuell: {ws}", f"     current: {ws}"))
        print(tr(f"     cd \"{work_link}\"   (wird pro Level umgehängt)",
                 f"     cd \"{work_link}\"   (re-points per level)"))
        print(tr(f"  Deine Datei(en)    : {cand}", f"  Your file(s)       : {cand}"))
        print("------------------------------------------------------------")
        print(tr("  Code schreiben, dann ENTER = bewerten.  'q'+ENTER = Abbruch.",
                 "  Write code, then ENTER = grade.  'q'+ENTER = quit."))
        print(tr("  Bei FALSCH: unbegrenzt erneut versuchen – erst bei RICHTIG",
                 "  On WRONG: unlimited retries – only on CORRECT"))
        print(tr("  geht es zum nächsten Level.",
                 "  do you advance to the next level."))
        ask_editor_once(os.path.join(ws, cand))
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
            line = sys.stdin.readline()
            if line == "":
                abort_exam = True
                break
            if line.strip().lower() == "q":
                if confirm_abort():
                    abort_exam = True
                    break
                continue
            passed = grade(ex_dir, ws, os.path.join(ws, cand))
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
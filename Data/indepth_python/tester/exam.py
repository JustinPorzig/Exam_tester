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

 Fehler-Analyse: jedes Bewertungs-Ereignis hängt eine Zeile an
 <repo>/state/analytics/python_events.md (append-only; nach jedem Exam
 werden gleiche Zeilen zu einer Nx-Zeile verdichtet; Aggregator:
 tools/error_report.py → state/reports/python_errors.md). Streak-Regel:
 ≥10× richtig in Folge → Subject ~10× seltener gestellt.
"""
import glob
import os
import random
import re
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


# ---- Fehler-Analyse (Streak-Gewichtung) ------------------------------------
# Jeder Bewertungsversuch hängt eine Ereignis-Zeile an
# <repo>/state/analytics/python_events.md an (geteilt über alle vier
# Python-Suiten). Nach jedem Exam werden gleiche aufeinanderfolgende Zeilen
# zu einer Zeile mit Nx-Zähler verdichtet (compact_log); Aggregator:
# tools/error_report.py → state/reports/python_errors.md.
# Streak-Regel: MATURE_STREAK (10)× richtig in Folge ohne Fehler → das
# Subject bekommt beim Exam-Start nur noch MATURE_FACTOR-faches Gewicht
# (also ~10× seltener gestellt).
MATURE_STREAK = 10
MATURE_FACTOR = 0.1

# Titel + Tabellen-Kopf/-Trennzeile des Ereignis-Logs (Markdown-Tabelle;
# Parser überspringen '#'/Leerzeilen sowie Kopf-/Trennzeilen: deren erste
# Zelle ist der Spaltenname ('time'/'epoch') oder besteht nur aus '-').
LOG_HEADER = ("# Event log – Python exams (append-only; identical rows are "
              "compacted to an Nx row after each exam)")
LOG_TABLE = "| time | suite | level | subject | result | reason |"
LOG_TABLE_SEP = "| --- | --- | --- | --- | --- | --- |"

# Result → Anzeigeform mit Status-Icon (Datei-Form des Logs). Der Parser
# entfernt das Icon wieder, interne Vergleiche nutzen Klartext-Werte.
_RES_DISPLAY = {"PASS": "✅ PASS", "FAIL": "❌ FAIL",
                "TIMEOUT": "⏰ TIMEOUT", "EXAM_END": "🏁 EXAM_END"}


def _res_disp(result):
    """Klartext-Result → Anzeigeform mit Status-Icon (unbekannt: unverändert)."""
    return _RES_DISPLAY.get(result, result)

_COUNT_PREFIX = re.compile(r"^(\d+)x(?: (.*))?$")


def _split_count(reason):
    """Zerlegt ein reason-Feld mit Nx-Zähler ('8x compile-error' bzw. '8x')
    in (Anzahl, Basis-Grund). Ohne Zähler: (1, reason)."""
    m = _COUNT_PREFIX.match(reason)
    if m:
        return int(m.group(1)), (m.group(2) or "")
    return 1, reason


def analytics_events_path():
    """Pfad zum (Suite-übergreifenden) Ereignis-Log der Python-Prüfungen."""
    return os.path.join(g_repo, "state", "analytics", "python_events.md")


def _parse_line(line):
    """Zerlegt eine Ereignis-Log-Zeile in 6 Felder (time, suite, level,
    subject, result, reason). Akzeptiert das Markdown-Tabellen-Format
    ('|'-getrennt, Zellen werden getrimmt) sowie das Legacy-Tab-Format.
    Leerzeilen, Kommentarzeilen ('#'), Tabellen-Kopf/-Trennzeilen und
    unvollständige Zeilen liefern None. Legacy-epoch-Zahlen werden in ein
    lesbares Zeit-Feld umgewandelt, das result-Feld auf den Klartext-Wert
    bereinigt (Status-Icon entfernt)."""
    line = line.rstrip("\n")
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None
    if stripped.startswith("|"):
        s = stripped[1:]
        if s.endswith("|"):
            s = s[:-1]
        parts = [c.strip() for c in s.split("|")]
    else:
        parts = line.split("\t")
    if len(parts) < 6:
        return None
    p0 = parts[0]
    # Kopfzeile ('time'/'epoch'), Trennzeile ('---') oder leer → überspringen
    if not p0 or p0 in ("time", "epoch") or set(p0) <= {"-"}:
        return None
    # Legacy-epoch-Zahl in lesbare Zeit umwandeln
    if p0.isdigit():
        parts[0] = time.strftime("%Y-%m-%d %H:%M:%S",
                                 time.localtime(int(p0)))
    # Status-Icon aus dem result-Feld entfernen ("✅ PASS" → "PASS")
    r = parts[4]
    i = 0
    while i < len(r) and ord(r[i]) > 127:
        i += 1
    while i < len(r) and r[i] == " ":
        i += 1
    parts[4] = r[i:]
    return tuple(parts[:6])


def _read_rows(path):
    """Liest die Datenzeilen eines Ereignis-Logs -> Liste von
    (epoch, suite, level, subject, result, reason)."""
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                parsed = _parse_line(line)
                if parsed is not None:
                    rows.append(parsed)
    except OSError:
        pass
    return rows


def _collapse(rows):
    """Fasst gleiche aufeinanderfolgende Zeilen (suite/level/subject/result/
    grund) zu einer Zeile mit Nx-Zähler zusammen (Anzahl = Summe,
    Epoch = erste des Laufs)."""
    out = []  # [epoch, suite, level, subject, result, count, basis]
    for epoch, suite, level, subject, result, reason in rows:
        count, base = _split_count(reason)
        if (out and out[-1][1:5] == [suite, level, subject, result]
                and out[-1][6] == base):
            out[-1][5] += count
        else:
            out.append([epoch, suite, level, subject, result, count, base])
    lines = []
    for epoch, suite, level, subject, result, count, base in out:
        if count > 1:
            reason = ("%dx %s" % (count, base)) if base else ("%dx" % count)
        else:
            reason = base
        lines.append((epoch, suite, level, subject, result, reason))
    return lines


def compact_log():
    """Verdichtet das Ereignis-Log: gleiche aufeinanderfolgende Zeilen →
    eine Zeile mit Nx-Zähler. Migriert dabei ein Legacy-Log
    (python_events.tsv → python_events.md). Best effort."""
    path = analytics_events_path()
    legacy = os.path.join(os.path.dirname(path), "python_events.tsv")
    try:
        rows = _read_rows(legacy) if os.path.isfile(legacy) else []
        rows.extend(_read_rows(path) if os.path.isfile(path) else [])
        if rows:
            with open(path, "w", encoding="utf-8") as f:
                f.write(LOG_HEADER + "\n\n")
                f.write(LOG_TABLE + "\n")
                f.write(LOG_TABLE_SEP + "\n")
                for row in _collapse(rows):
                    f.write("| %s | %s | %s | %s | %s | %s |\n"
                            % (row[0], row[1], row[2], row[3],
                               _res_disp(row[4]), row[5]))
        if os.path.isfile(legacy):
            os.remove(legacy)
    except Exception:
        pass

g_repo = ""    # Repo-Wurzel (aus g_root abgeleitet) – in main() gesetzt
g_suite = ""   # Name dieser Suite (= Data-Ordnername) – in main() gesetzt

_FAIL_LINE = re.compile(r"^\s+FAIL\s*:\s*(.*)$")
_REASON_LINE = re.compile(r"^\s*\[REASON\]\s*(\S.*)$")


def record_event(subject, level, result, reason=""):
    """Hängt eine Ereignis-Zeile an (Markdown-Tabellenzeile: time | suite |
    level | subject | result | reason; '|' im Grund wird zu ' '; das
    result-Feld bekommt sein Status-Icon). Best effort – wirft nie in
    die Prüfung."""
    try:
        path = analytics_events_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fresh = not os.path.exists(path)
        with open(path, "a", encoding="utf-8") as f:
            if fresh:
                f.write(LOG_HEADER + "\n\n")
                f.write(LOG_TABLE + "\n")
                f.write(LOG_TABLE_SEP + "\n")
            f.write("| %s | %s | %s | %s | %s | %s |\n" % (
                time.strftime("%Y-%m-%d %H:%M:%S"), g_suite, str(level),
                str(subject), _res_disp(result),
                " ".join(str(reason).split()).replace("|", " ")[:300]))
    except OSError:
        pass


def load_streaks():
    """{subject: Serie} – aufeinanderfolgende PASS-Ereignisse am Ende des
    Logs (FAIL/TIMEOUT setzt auf 0; Nx-Zähler werden mitgezählt). Wird pro
    Exam-Start einmal gelesen."""
    streaks = {}
    try:
        with open(analytics_events_path(), encoding="utf-8") as f:
            for line in f:
                parsed = _parse_line(line)
                if parsed is None:
                    continue
                subject, result = parsed[3], parsed[4]
                count, _base = _split_count(parsed[5])
                if result == "PASS":
                    streaks[subject] = streaks.get(subject, 0) + count
                elif result in ("FAIL", "TIMEOUT"):
                    streaks[subject] = 0
    except OSError:
        pass
    return streaks


def pick_weighted(names, streaks):
    """Zufällige, gewichtete Auswahl: Serie ≥ MATURE_STREAK → Gewicht
    MATURE_FACTOR (andere 1.0) – gemeisterte Subjects erscheinen seltener."""
    weights = [MATURE_FACTOR if streaks.get(n, 0) >= MATURE_STREAK else 1.0
               for n in names]
    r = random.random() * sum(weights)
    acc = 0.0
    for n, w in zip(names, weights):
        acc += w
        if r <= acc:
            return n
    return names[-1]


def parse_fail_lines(out):
    """Extrahiert Fehlergründe aus der Harness-Ausgabe: bevorzugt die
    stabilen "[REASON] <token>"-Zeilen (max. 3, deduppliziert, mit
    " ; " getrennt); Fallback: die "  FAIL : <desc>"-Zeilen (altes
    Verhalten, gleicher Join). Leerer String, falls beides fehlt –
    grade() liefert dann den letzten Ausweich-Grund."""
    tokens = []
    descs = []
    for line in out.splitlines():
        m = _REASON_LINE.match(line)
        if m:
            tok = m.group(1).strip()
            if tok and tok not in tokens:
                tokens.append(tok)
            continue
        m = _FAIL_LINE.match(line)
        if m:
            desc = m.group(1).strip()
            if desc and desc not in descs:
                descs.append(desc)
    if tokens:
        return " ; ".join(tokens[:3])
    return " ; ".join(descs[:3])


def refresh_reports():
    """Erzeugt state/reports/*.md neu (best effort; start.sh macht es
    zusätzlich nach jeder Prüfung)."""
    try:
        tools = os.path.join(g_repo, "tools")
        if tools not in sys.path:
            sys.path.insert(0, tools)
        import error_report
        error_report.main(["--quiet"])
    except Exception:
        pass


def tr(de, en):
    """Wählt einen UI-Text zur Laufzeit: Deutsch oder Englisch."""
    return en if g_lang_en else de


def green(s):
    """Grün einfärben (wirkt nur wenn g_color)."""
    return f"\033[32m{s}\033[0m" if g_color else s


def red(s):
    """Rot einfärben (wirkt nur wenn g_color)."""
    return f"\033[31m{s}\033[0m" if g_color else s


def time_col(s, rem):
    """Timer-Färbung nach Restzeit-Anteil: grün >= 50 %, gelb >= 20 %,
    rot+fett < 20 % (wirkt nur bei g_color)."""
    if not g_color:
        return s
    frac = (rem / g_limit) if g_limit > 0 else 1.0
    col = "\033[32m" if frac >= 0.5 else ("\033[33m" if frac >= 0.2 else "\033[1;31m")
    return f"{col}{s}\033[0m"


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
    """Führt den Harness gegen die Kandidaten-Datei aus.
    Rückgabe: (result, reason) – result ∈ 'PASS'/'FAIL'/'TIMEOUT';
    reason = Fehlergrund (stabile [REASON]-Tokens, Fallback: Test-
    Beschreibungen der Harness-Ausgabe; max. 3)."""
    harness = os.path.join(ex_dir, "harness.py")
    cmd = [sys.executable, harness, cand_path]
    timeout_s = g_grade_timeout
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout_s)
        out = (r.stdout or "") + (r.stderr or "")
        if out.strip():
            print(out.rstrip())
        if r.returncode == 0:
            return ("PASS", "")
        reason = parse_fail_lines(out)
        if not reason:
            # Kein strukturierter Grund: letzte nicht-leere Ausgabezeile
            # als Ausweich-Grund notieren (z. B. Traceback-Ende oder
            # "FEHLER: ..."-Zeile von resolve_func)
            for line in reversed(out.splitlines()):
                if line.strip():
                    reason = line.strip()[:160]
                    break
        if not reason:
            reason = f"test-failed (exit {r.returncode})"
        return ("FAIL", reason)
    except subprocess.TimeoutExpired:
        print(tr(f">>> Bewertung-Timeout nach {timeout_s} Sekunden – 0 Punkte.",
                 f">>> Grading timeout after {timeout_s} seconds – 0 points."))
        return ("TIMEOUT", f"timeout after {timeout_s}s")


def banner(num_levels):
    print("\n============================================================")
    print("   RANK-0x – PYTHON EXAM  %s"
          % tr("(Prüfungsumgebung)", "(exam environment)"))
    print("============================================================")
    print("  %s" % tr("Regeln:", "Rules:"))
    print("   - %s" % tr("%d Level, pro Level genau 1 Frage (zufällig aus dem Pool)" % num_levels,
                         "%d levels, exactly 1 question per level (random from the pool)" % num_levels))
    print("   - %s" % tr("Unendlich viele Versuche pro Level – erst bei RICHTIG weiter",
                         "Unlimited attempts per level – advance only on CORRECT"))
    if g_limit >= 3600 and g_limit % 3600 == 0:
        print("   - %s" % tr("Gesamttimer: %d Stunden für alle %d Fragen" % (g_limit // 3600, num_levels),
                             "Overall timer: %d hours for all %d questions" % (g_limit // 3600, num_levels)))
    else:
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
    # Result-Dateien archivieren statt löschen (#11): state/history/ bleibt
    # die permanente Ergebnis-Historie (überlebt auch reset_state).
    hist = os.path.join(state_dir, "history")
    n = 0
    old_results = sorted(glob.glob(os.path.join(state_dir, "result_*.txt")))
    if old_results:
        os.makedirs(hist, exist_ok=True)
        for f in old_results:
            try:
                shutil.move(f, os.path.join(hist, os.path.basename(f)))
                n += 1
            except OSError:
                pass
    print(tr("Alter Prüfungsstand gelöscht (neuer Durchgang): %s, "
             "state/exam.state, %d Result-Datei(en) → state/history/." % (g_work_root or "-", n),
             "Old exam state wiped (new attempt): %s, "
             "state/exam.state, %d result file(s) → state/history/." % (g_work_root or "-", n)))


def main():
    global g_root, g_limit, g_start, g_score, g_lang_en, g_color, g_clear
    global g_grade_timeout
    global g_work_root
    global g_repo, g_suite
    g_root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
        os.path.dirname(os.path.abspath(__file__)))
    g_root = os.path.abspath(g_root)
    g_repo = os.path.dirname(os.path.dirname(g_root))
    g_suite = os.path.basename(g_root)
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
    # Streak-Gewichtung: einmal pro Exam-Start aus dem Ereignis-Log lesen
    streaks = load_streaks()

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
    abort_exam = False   # Nutzer hat abgebrochen (q / EOF / Ctrl+C)
    timeout_hit = False  # Gesamtes Zeitlimit erreicht
    warned_25 = False    # 25-%-Restzeit-Warnung bereits ausgegeben
    warned_10 = False    # 10-%-Restzeit-Warnung bereits ausgegeben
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
            # Gewichtete Auswahl: Serie ≥ MATURE_STREAK → MATURE-faches
            # Gewicht (Subject ~10× seltener gestellt)
            chosen = pick_weighted(names, streaks)

        ex_dir = os.path.join(level_dir, chosen)
        ser = streaks.get(chosen, 0)
        badge = f" 🔥x{ser}" if ser >= 2 else ""
        print("\n============================================================")
        print("  " + tr(f"LEVEL {i + 1}/{num_levels} – Aufgabe: {chosen}{badge}",
                        f"LEVEL {i + 1}/{num_levels} – Question: {chosen}{badge}"))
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
        print(tr(f"  📁 Schreibordner : {g_work_root}   (Level {i + 1}/{num_levels}: {chosen})",
                 f"  📁 Your folder   : {g_work_root}   (Level {i + 1}/{num_levels}: {chosen})"))
        print(tr(f"     Datei(en)     : {cand}",
                 f"     File(s)       : {cand}"))
        if proto:
            print(tr(f"     Prototyp      : {proto} (vorbefüllt)",
                     f"     Prototype     : {proto} (prefilled)"))
        print(tr("     Code schreiben, dann ENTER = bewerten.  'q'+ENTER = Abbruch.",
                 "     Write code, then ENTER = grade.  'q'+ENTER = quit."))
        print("------------------------------------------------------------")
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
            # Timer-Warnung bei 25 % / 10 % Restzeit (je einmal, mit Bell)
            rem = max(0, time_left())
            if not warned_25 and rem > 0 and rem * 4 <= g_limit:
                warned_25 = True
                print(f"\a{tr('⚠️  Nur noch ~25 % Zeit – pace dich!', '⚠️  Only ~25% of the time left – pick up the pace!')}")
            if not warned_10 and rem > 0 and rem * 10 <= g_limit:
                warned_10 = True
                print(f"\a{tr('⚠️  Nur noch ~10 % Zeit – Finale!', '⚠️  Only ~10% of the time left – final sprint!')}")
            dots = "●" * i + "○" * (num_levels - i)
            print(f"[L{i + 1}/{num_levels} ⏱{time_col(fmt_left(), rem)} {dots} {g_score}/{TOTAL_POINTS}] >>> ",
                  end="", flush=True)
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
                result, reason = grade(ex_dir, ws, os.path.join(ws, cand))
            except KeyboardInterrupt:
                # Ctrl+C während der Bewertung: Rückfrage, dann.retry weiter
                if confirm_abort():
                    abort_exam = True
                    break
                continue
            attempts += 1
            passed = (result == "PASS")
            record_event(chosen, level_name, result, reason)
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
    elapsed = max(0, int(time.time()) - g_start)
    print(tr(f"  Dauer: {elapsed // 3600:02d}:{(elapsed % 3600) // 60:02d}:{elapsed % 60:02d}",
             f"  Duration: {elapsed // 3600:02d}:{(elapsed % 3600) // 60:02d}:{elapsed % 60:02d}"))
    print(f"  📊 Reports: {g_repo}/state/reports/python_errors.md · {g_repo}/state/analytics/python_events.md")
    print(tr(f"  Ergebnis gespeichert in: {result_path}",
             f"  Result saved to: {result_path}"))
    if abort_exam or timeout_hit:
        print("\a", end="")
    print("============================================================")
    write_state(levels_done, tr("BEENDET", "FINISHED"))
    # Grund des Exam-Endes: Abbruch / Zeitlimit / regulär
    if abort_exam:
        end_cause = "🛑 aborted;"
    elif timeout_hit:
        end_cause = "⏰ time limit reached;"
    else:
        end_cause = ""
    record_event("_exam_end", "-", "EXAM_END",
                 "%sscore=%d/%d;done=%d/%d" % (end_cause, g_score,
                                               TOTAL_POINTS, levels_done,
                                               num_levels))
    compact_log()
    refresh_reports()
    return 0


if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""Error-Reports für die Exam-Suite – eine Report-Datei pro Exam-Typ.

Datenquelle: Append-Only-Ereignis-Logs, die tester/exam.py (Python-Exame)
und tester/exam.c (C-Prüfung) nach jedem Bewertungsversuch schreiben:

    <repo>/state/analytics/c_events.md       – C-Prüfung (Rank 02)
    <repo>/state/analytics/python_events.md – alle 4 Python-Prüfungen

Log-Zeilen (Markdown-Tabelle): time | suite | level | subject | result | reason
  result = ✅ PASS | ❌ FAIL | ⏰ TIMEOUT | 🏁 EXAM_END
  reason = Fehlergrund (stabile Tokens aus den "[REASON] <token>"-Zeilen
           der Harnesses; Fallback: "[FAIL] <name>: ..." bzw.
           "  FAIL : <desc>"); nach jedem Exam
           werden gleiche Zeilen zu einer Nx-Zeile verdichtet
           („8x compile-error" = 8× derselbe Grund)

Ausgabe – wird nach jeder Prüfung automatisch (start.sh) bzw. per
`make reports` neu erzeugt:

    <repo>/state/reports/c_exam_errors.md
    <repo>/state/reports/python_errors.md

Je mehr Prüfungen der Kandidat macht, desto ausführlicher werden die Reports:
Alle Ereignisse bleiben dauerhaft erhalten. Reset = state/analytics/*.md
löschen. Legacy-Logs (*.tsv) werden einmalig automatisch migriert.

Streak-Regel (derselbe Schwellwert in exam.py / exam.c / hier): Ein Subject,
das MATURE_STREAK (10)-mal in Folge ohne Fehler richtig beantwortet wurde,
erhält beim nächsten Exam-Start nur noch MATURE_FACTOR-faches (0.1)
Auswahl-Gewicht – also about 10x seltener gestellt (gemeisterte Subjects
tauchen seltener auf).
"""
import os
import re
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MATURE_STREAK = 10   # Serien ohne Fehler -> Gewicht x MATURE_FACTOR
MATURE_FACTOR = 0.1  # Auswahl-Gewicht für „seltener gestellte“ Subjects

# Titel + Tabellen-Kopf/-Trennzeile neuer/migrierter Ereignis-Logs
# (Markdown-Tabelle; Parser überspringen '#'/Leerzeilen sowie Kopf-/
# Trennzeilen: deren erste Zelle ist der Spaltenname ('time'/'epoch')
# oder besteht nur aus '-').
LOG_HEADER = ("# Event log (append-only; identical rows are compacted to an "
              "Nx row after each exam)")
LOG_TABLE = "| time | suite | level | subject | result | reason |"
LOG_TABLE_SEP = "| --- | --- | --- | --- | --- | --- |"

# Result → Anzeigeform mit Status-Icon (Datei-Form des Logs)
_RES_DISPLAY = {"PASS": "✅ PASS", "FAIL": "❌ FAIL",
                "TIMEOUT": "⏰ TIMEOUT", "EXAM_END": "🏁 EXAM_END"}


def _res_disp(result):
    """Klartext-Result → Anzeigeform mit Status-Icon (unbekannt: unverändert)."""
    return _RES_DISPLAY.get(result, result)

_COUNT_PREFIX = re.compile(r"^(\d+)x(?: (.*))?$")
_MAX_EXPAND = 100000  # Sicherheitslimit beim Aufblasen einer Nx-Zeile


def _split_count(reason):
    """Zerlegt ein reason-Feld mit Nx-Zähler ('8x compile-error' bzw. '8x')
    in (Anzahl, Basis-Grund). Ohne Zähler: (1, reason)."""
    m = _COUNT_PREFIX.match(reason)
    if m:
        return int(m.group(1)), (m.group(2) or "")
    return 1, reason


# (typ-key, ereignis-datei, report-titel, report-datei, spalte-suite?)
TYPES = [
    ("c_exam", "c_events.md", "C-Prüfung (Rank 02)",
     "c_exam_errors.md", False),
    ("python", "python_events.md", "Python-Prüfungen (alle 4 Python-Exame)",
     "python_errors.md", True),
]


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


def read_events(path):
    """Liest ein Ereignis-Log (Markdown-Tabelle oder Legacy-Tab-Format;
    Kopf-/Trennzeilen wird übersprungen) -> Liste von Tupeln.

    Tuple: (time, suite, level, subject, result, reason). Eine fehlende
    Datei ergibt einfach keine Ereignisse. Nx-Zähler werden aufgeblasen:
    eine '55x compile-error'-Zeile liefert 55 Ereignisse mit Grund
    'compile-error'.
    """
    events = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                parsed = _parse_line(line)
                if parsed is None:
                    continue
                count, base = _split_count(parsed[5])
                events.extend([parsed[:5] + (base,)]
                              * min(count, _MAX_EXPAND))
    except OSError:
        pass
    return events


def _collapse(rows):
    """Fasst gleiche aufeinanderfolgende Zeilen (suite/level/subject/result/
    grund) zu einer Zeile mit Nx-Zähler zusammen (Anzahl = Summe,
    Zeit = erste des Laufs)."""
    out = []  # [time, suite, level, subject, result, count, basis]
    for tstr, suite, level, subject, result, reason in rows:
        count, base = _split_count(reason)
        if (out and out[-1][1:5] == [suite, level, subject, result]
                and out[-1][6] == base):
            out[-1][5] += count
        else:
            out.append([tstr, suite, level, subject, result, count, base])
    lines = []
    for tstr, suite, level, subject, result, count, base in out:
        if count > 1:
            reason = ("%dx %s" % (count, base)) if base else ("%dx" % count)
        else:
            reason = base
        lines.append((tstr, suite, level, subject, result, reason))
    return lines


def migrate_legacy(an_dir):
    """Konvertiert Legacy-Ereignis-Logs *.tsv einmalig nach *.md
    (verdichtet gleiche Zeilen auf Nx-Zähler) und entfernt sie."""
    try:
        os.makedirs(an_dir, exist_ok=True)
    except OSError:
        return
    for _key, ev_file, _title, _rep_file, _show in TYPES:
        old = os.path.join(an_dir, ev_file[:-len(".md")] + ".tsv")
        if not os.path.isfile(old):
            continue
        try:
            rows = []
            with open(old, encoding="utf-8") as f:
                for line in f:
                    parsed = _parse_line(line)
                    if parsed is not None:
                        rows.append(parsed)
            new = os.path.join(an_dir, ev_file)
            fresh = not os.path.isfile(new)
            with open(new, "a", encoding="utf-8") as f:
                if fresh:
                    f.write(LOG_HEADER + "\n\n")
                    f.write(LOG_TABLE + "\n")
                    f.write(LOG_TABLE_SEP + "\n")
                for row in _collapse(rows):
                    f.write("| %s | %s | %s | %s | %s | %s |\n"
                            % (row[0], row[1], row[2], row[3],
                               _res_disp(row[4]), row[5]))
            os.remove(old)
        except OSError:
            pass


def _streaks(events):
    """{(suite, subject): Serie} – aufeinanderfolgende PASS-Ereignisse am
    Ende des Logs (chronologisch; FAIL/TIMEOUT setzt auf 0 zurück)."""
    run = {}
    for _ts, suite, _level, subject, result, _reason in events:
        if result == "PASS":
            run[(suite, subject)] = run.get((suite, subject), 0) + 1
        elif result in ("FAIL", "TIMEOUT"):
            run[(suite, subject)] = 0
    return run


def _score_avg(events):
    """Durchschnittliche Punktzahl (%) aus EXAM_END-Ereignissen; None."""
    vals = []
    for _ts, _suite, _lvl, _subj, result, reason in events:
        if result != "EXAM_END":
            continue
        m = re.search(r"score=(\d+)/(\d+)", reason)
        if m and int(m.group(2)) > 0:
            vals.append(int(m.group(1)) / int(m.group(2)))
    if not vals:
        return None
    return 100.0 * sum(vals) / len(vals)


def build_report(title, show_suite, events):
    """Aggregiert Ereignisse -> Markdown-Report (String)."""
    streaks = _streaks(events)
    stats = {}  # (suite, subject) -> Dict
    exam_ends = Counter()
    for ts, suite, level, subject, result, reason in events:
        if result == "EXAM_END":
            exam_ends[suite] += 1
            continue
        st = stats.setdefault((suite, subject), {
            "attempts": 0, "pass": 0, "fail": 0, "timeout": 0,
            "levels": set(), "reasons": Counter(), "last": "",
        })
        st["attempts"] += 1
        st["levels"].add(level)
        if result == "PASS":
            st["pass"] += 1
        elif result == "TIMEOUT":
            st["timeout"] += 1
        else:
            st["fail"] += 1
        for part in reason.split(" | "):
            part = part.strip()
            if part:
                st["reasons"][part] += 1
        st["last"] = max(st["last"], ts)
    avg = _score_avg(events)
    n_att = sum(s["attempts"] for s in stats.values())
    n_pass = sum(s["pass"] for s in stats.values())
    n_fail = sum(s["fail"] for s in stats.values())
    n_to = sum(s["timeout"] for s in stats.values())

    out = []
    out.append("# Error-Report – %s" % title)
    out.append("")
    out.append("> Automatisch erzeugt von `tools/error_report.py` – wird nach "
               "jeder Prüfung aktualisiert.")
    out.append("> Je mehr Prüfungen absolviert werden, desto ausführlicher wird "
               "dieser Report (alle Ereignisse bleiben erhalten).")
    out.append("")
    out.append("- **Erzeugt**: %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    out.append("- **Absolvierte Exame**: %d" % sum(exam_ends.values()))
    out.append("- **Bewertungsversuche**: %d  (✓ %d richtig · ✗ %d falsch · "
               "⏱ %d Timeout)" % (n_att, n_pass, n_fail, n_to))
    if avg is not None:
        out.append("- **Ø Punktzahl (abgeschlossene Exame)**: %.0f %%" % avg)
    out.append("")
    if not stats:
        out.append("_Noch keine Daten – der Report füllt sich automatisch, "
                   "sobald Prüfungen absolviert werden._")
        out.append("")
        return "\n".join(out)

    out.append("## Subject-Übersicht (sortiert nach Fehlschlägen)")
    out.append("")
    if show_suite:
        out.append("| Subject | Suite | Level | Versuche | ✓ | ✗ | ⏱ "
                   "| Erfolgsquote | Serie | Hinweis |")
        out.append("|---|---|---|---|---|---|---|---|---|---|")
    else:
        out.append("| Subject | Level | Versuche | ✓ | ✗ | ⏱ | "
                   "Erfolgsquote | Serie | Hinweis |")
        out.append("|---|---|---|---|---|---|---|---|---|")
    rows = sorted(stats.items(),
                  key=lambda kv: (-kv[1]["fail"], -kv[1]["attempts"], kv[0]))
    for (suite, subject), st in rows:
        att = st["attempts"]
        rate = (100.0 * st["pass"] / att) if att else 0.0
        ser = streaks.get((suite, subject), 0)
        note = ("⚠️ Serie ≥ %d → wird seltener gestellt" % MATURE_STREAK
                if ser >= MATURE_STREAK else "")
        lvl = ",".join(sorted(st["levels"]))
        if show_suite:
            out.append("| %s | %s | %s | %d | %d | %d | %d | %.0f %% | %d | %s |"
                       % (subject, suite, lvl, att, st["pass"], st["fail"],
                          st["timeout"], rate, ser, note))
        else:
            out.append("| %s | %s | %d | %d | %d | %d | %.0f %% | %d | %s |"
                       % (subject, lvl, att, st["pass"], st["fail"],
                          st["timeout"], rate, ser, note))
    out.append("")

    out.append("## Details pro Subject")
    out.append("")
    for (suite, subject), st in rows:
        ser = streaks.get((suite, subject), 0)
        out.append("### %s" % subject)
        out.append("")
        out.append("- Suite: %s · Level: %s · Versuche: %d · ✓ %d · ✗ %d · "
                   "⏱ %d · Serie: %d"
                   % (suite, ",".join(sorted(st["levels"])), st["attempts"],
                      st["pass"], st["fail"], st["timeout"], ser))
        if st["last"]:
            out.append("- Letzte Aktivität: %s" % st["last"])
        if st["reasons"]:
            out.append("- Häufige Fehler (Top %d):" % min(5, len(st["reasons"])))
            for reason, cnt in st["reasons"].most_common(5):
                out.append("  - %d× `%s`" % (cnt, reason[:120]))
        out.append("")
    return "\n".join(out)


def _summary_main():
    """--summary: kompakte Statistik je Suite auf stdout (reine Ausgabe,
    schreibt keine Dateien).

    Eine Zeile pro Suite: absolvierte Exame, Bewertungsversuche, ✓/✗/⏰,
    Ø-Punktzahl; darunter die Top-3-Fehlergründe (aus den verdichteten
    Nx-Zählern rekonstruiert).
    """
    an = os.path.join(ROOT, "state", "analytics")
    lines = []
    for _key, ev_file, _title, _rep_file, _show in TYPES:
        events = read_events(os.path.join(an, ev_file))
        by_suite = {}
        for e in events:
            by_suite.setdefault(e[1], []).append(e)
        for suite in sorted(by_suite):
            evs = by_suite[suite]
            ends = sum(1 for e in evs if e[4] == "EXAM_END")
            att = sum(1 for e in evs if e[4] in ("PASS", "FAIL", "TIMEOUT"))
            n_pass = sum(1 for e in evs if e[4] == "PASS")
            n_fail = sum(1 for e in evs if e[4] == "FAIL")
            n_to = sum(1 for e in evs if e[4] == "TIMEOUT")
            avg = _score_avg(evs)
            reasons = Counter()
            for e in evs:
                if e[4] in ("FAIL", "TIMEOUT"):
                    _cnt, base = _split_count(e[5])
                    if base:
                        reasons[base] += _cnt
            lines.append("📊 %s: %d exams · %d attempts · ✓ %d · ✗ %d · ⏰ %d%s"
                         % (suite, ends, att, n_pass, n_fail, n_to,
                            (" · avg %.0f %%" % avg) if avg is not None else ""))
            if reasons:
                top = " · ".join("%dx %s" % (c, r[:60])
                                 for r, c in reasons.most_common(3))
                lines.append("   Top errors: %s" % top)
    if not lines:
        lines.append("📊 No exam data yet / Noch keine Prüfungsdaten")
    print("\n".join(lines))
    return 0


def main(argv=None):
    """Erzeugt beide Reports; Rückgabe 0 bei Erfolg. --quiet: ohne Ausgabe;
    --summary: kompakte Statistik je Suite auf stdout (schreibt keine Dateien)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--summary" in argv:
        return _summary_main()
    quiet = ("-q" in argv) or ("--quiet" in argv)
    an = os.path.join(ROOT, "state", "analytics")
    rep = os.path.join(ROOT, "state", "reports")
    os.makedirs(rep, exist_ok=True)
    migrate_legacy(an)
    written = 0
    errors = 0
    for _key, ev_file, title, rep_file, show_suite in TYPES:
        events = read_events(os.path.join(an, ev_file))
        text = build_report(title, show_suite, events)
        path = os.path.join(rep, rep_file)
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            written += 1
        except OSError as exc:
            errors += 1
            sys.stderr.write("Fehler beim Schreiben von %s: %s\n" % (path, exc))
    if not quiet:
        print("Error-Reports: state/reports/c_exam_errors.md · "
              "state/reports/python_errors.md (%d geschrieben, %d Fehler)"
              % (written, errors))
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
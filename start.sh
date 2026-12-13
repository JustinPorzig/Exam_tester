#!/usr/bin/env bash
# =========================================================================
# start.sh – Exam-Suite Launcher: Auswahlmenue für alle drei Exame.
#
#   ./start.sh           → interaktives Auswahlmenue
#   ./start.sh 1|2|3     → Prüfung direkt starten (1=C, 2=Py Basic, 3=Py Medium)
#   ./start.sh verify    → Test-Suiten aller Exame fahren (make verify)
#
# Env-Variablen der Einzel-Prüfungen werden durchgereicht:
#   EXAM_TIME=<sek>, EXAM_LANG=de|en, EXAM_CFLAGS="<flags>",
#   EXAM_FORCE_LEVELn=<subject-name> (nur wenn das Subject existiert)
# =========================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

C_DIR="$HERE/c_exam"
PYB_DIR="$HERE/python_basic"
PYM_DIR="$HERE/python_medium"

menu() {
    echo ""
    echo "============================================================"
    echo "  EXAM SUITE – Bitte Prüfung wählen:"
    echo "============================================================"
    echo "   1) C Exam         – 4 Level, C-Pool      (41 Subjects)"
    echo "   2) Python Basic   – 6 Level, Python-Pool (14 Subjects)"
    echo "   3) Python Medium  – 4 Level, Python-Pool (7 Subjects)"
    echo "   4) Test-Suiten aller Exame prüfen (verify)"
    echo "   0) Beenden"
    echo "------------------------------------------------------------"
    echo "  (Live-Timer als Statuszeile läuft automatisch mit – jede Sekunde)"
    echo "  (Aufgabensprache: EXAM_LANG=en ./start.sh – Standard: Deutsch)"
    echo "============================================================"
    printf "  Auswahl: "
}

start_exam() {  # $1 = Prüfungs-Verzeichnis
    cd "$1" && ./start_exam.sh
}

verify_all() {
    for d in "$C_DIR" "$PYB_DIR" "$PYM_DIR"; do
        echo ""
        echo "=== Test-Suite: $(basename "$d")"
        ( cd "$d" && ./run_tests.sh ) | tail -1
    done
}

arg="${1:-}"
case "$arg" in
    1) start_exam "$C_DIR"; exit $? ;;
    2) start_exam "$PYB_DIR"; exit $? ;;
    3) start_exam "$PYM_DIR"; exit $? ;;
    verify) verify_all; exit 0 ;;
    "") ;;
    *) echo "Unbekannte Option: $arg (erwartet: 1, 2, 3, verify)" >&2; exit 2 ;;
esac

while true; do
    menu
    read -r choice || break
    case "$choice" in
        1) start_exam "$C_DIR" ;;
        2) start_exam "$PYB_DIR" ;;
        3) start_exam "$PYM_DIR" ;;
        4) verify_all ;;
        0|q|Q) break ;;
        *) echo "  Ungültige Auswahl: '$choice'" ;;
    esac
done
echo "Auf Wiedersehen!"
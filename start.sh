#!/usr/bin/env bash
# =========================================================================
# start.sh – Exam-Suite Launcher: Auswahlmenue für alle fünf Exame.
#
#   ./start.sh           → interaktives Auswahlmenue
#   ./start.sh 1|2|3|4|5 → Prüfung direkt starten (1=C, 2=Py Basic, 3=Py Medium,
#                           4=Challenging Python, 5=In Depth Python)
#   ./start.sh verify    → Test-Suiten aller Exame fahren (make verify)
#   ./start.sh --list    → alle Subject-Pools pro Level anzeigen
#
# Error-Reports: nach jeder Prüfung aktualisiert (state/reports/*.md;
# Ereignis-Logs: state/analytics/*.md – gleiche Zeilen werden pro Exam zu
# einer Nx-Zeile verdichtet; Aggregator: tools/error_report.py).
#
# Prüfungs-Daten liegen unter Data/<exam>/; Kandidaten-Code zentral unter
# <repo>/WORK/<exam>/ (Override: EXAM_WORK_ROOT=<dir>).
#
# Persistente Einstellungen (optional): ~/.config/exam-tester/config
#   (Shell-Style KEY=VALUE, z. B. EXAM_LANG=en, EXAM_TIME=10800,
#    EXAM_CLEAR_SCREEN=0). Env-Variablen gewinnen immer gegen die Datei.
#
# Env-Variablen der Einzel-Prüfungen werden durchgereicht:
#   EXAM_TIME=<sek>, EXAM_CFLAGS="<flags>",
#   EXAM_FORCE_LEVELn=<subject-name> (nur wenn das Subject existiert),
#   EXAM_WORK_ROOT=<dir> (Ablage für Kandidaten-Code; Default pro Exam:
#   <repo>/WORK/<exam> – wird von start.sh gesetzt)
#   bzw. "e"/"E" werden akzeptiert, alles andere erzeugt einen Fehler + erneute
#   Frage. Enter/EOF (kein Terminal) = Standard EN. Ist EXAM_LANG bereits gesetzt
#   (z. B. `EXAM_LANG=en ./start.sh`), entfällt die Frage; ungültige Werte
#   (nicht de/en) → Fehler + Exit 2.
# =========================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

C_DIR="$HERE/Data/c_exam"
PYB_DIR="$HERE/Data/python_basic"
PYM_DIR="$HERE/Data/python_medium"
CHP_DIR="$HERE/Data/challenging_python"
INP_DIR="$HERE/Data/indepth_python"

# ---- Persistente Einstellungen (optional) ----------------------------------
# ~/.config/exam-tester/config im Shell-Style KEY=VALUE. Übernommen wird nur,
# was nicht schon als Env-Variable gesetzt ist – Env gewinnt immer.
CONF_FILE="${XDG_CONFIG_HOME:-$HOME/.config}/exam-tester/config"
if [ -f "$CONF_FILE" ]; then
    while IFS='=' read -r cfg_k cfg_v; do
        case "$cfg_k" in
            EXAM_LANG|EXAM_TIME|EXAM_CFLAGS|EXAM_CLEAR_SCREEN)
                if [ -z "${!cfg_k:-}" ]; then
                    export "$cfg_k=$cfg_v"
                fi
                ;;
        esac
    done < "$CONF_FILE"
fi

# ---- Aufgabensprache (DE/EN) -------------------------------------------------
# Interaktive Auswahl beim Start. Streng: nur "d"/"D" → Deutsch bzw. "e"/"E" →
# Englisch; alles andere ist ein Fehler → Fehlermeldung + erneute Frage. Enter/
# EOF (kein Terminal) = Standard EN. Ist EXAM_LANG bereits in der Umgebung
# gesetzt, wird die Frage übersprungen (z. B. für Skripte: EXAM_LANG=en ./start.sh).
if [ -z "${EXAM_LANG:-}" ] && [ "${1:-}" != "verify" ]; then
    if [ -t 0 ]; then
        while true; do
            printf '  Aufgabensprache / Assignment language – [D]eutsch / [E]nglish (Standard: E; nur d/e): '
            if ! IFS= read -r lang_choice; then
                EXAM_LANG=en  # EOF/Ctrl-D → Standard EN
                break
            fi
            _lc=$(printf '%s' "${lang_choice:-}" | tr '[:upper:]' '[:lower:]')
            case "$_lc" in
                d) EXAM_LANG=de; break ;;
                e) EXAM_LANG=en; break ;;
                *) echo "    Fehler/Error: bitte nur 'd' (Deutsch) oder 'e' (English) – erneut/retry." ;;
            esac
        done
    else
        EXAM_LANG=en
    fi
fi
# Extern gesetztes EXAM_LANG strikt prüfen: nur de|en (case-insensitive),
# sonst Fehler + Exit 2. So bekommen Menü und alle Kindprozesse (Prüfungs-
# Controller, Harnesses) einen sauberen Wert.
_ll=$(printf '%s' "${EXAM_LANG:-en}" | tr '[:upper:]' '[:lower:]')
case "$_ll" in
    de|en) EXAM_LANG="$_ll" ;;
    *)
        echo "Fehler/Error: EXAM_LANG='${EXAM_LANG}' ungültig/invalid (erwartet/expected: de|en)" >&2
        exit 2
        ;;
esac
export EXAM_LANG

menu() {
    local l_title l_1 l_2 l_3 l_4 l_5 l_6 l_7 l_0 l_timer l_lang l_rep l_choice
    if [ "${EXAM_LANG}" = "en" ]; then
        l_title="  EXAM SUITE – Please choose an exam:"
        l_1="   1) C Exam             – 4 levels, C pool      (38 subjects)"
        l_2="   2) Python Basic       – 6 levels, Python pool (14 subjects)"
        l_3="   3) Python Medium      – 4 levels, Python pool (7 subjects)"
        l_4="   4) Challenging Python – 3 levels, Python pool (9 subjects)"
        l_5="   5) In Depth Python    – 2 levels, Python pool (9 subjects)"
        l_6="   6) Run all exam test suites (verify)"
        l_7="   7) List subject pools per level (--list)"
        l_0="   0) Quit"
        l_timer="  (Time left is shown in the level prompt, e.g. [L1/4 02:59:26])"
        l_lang="  (Assignment language: ${EXAM_LANG} – change: EXAM_LANG=en|de ./start.sh)"
        l_rep="  (Error reports: state/reports/c_exam_errors.md · python_errors.md – updated after each exam)"
        l_choice="  Choice: "
    else
        l_title="  EXAM SUITE – Bitte Prüfung wählen:"
        l_1="   1) C Exam             – 4 Level, C-Pool      (38 Subjects)"
        l_2="   2) Python Basic       – 6 Level, Python-Pool (14 Subjects)"
        l_3="   3) Python Medium      – 4 Level, Python-Pool (7 Subjects)"
        l_4="   4) Challenging Python – 3 Level, Python-Pool (9 Subjects)"
        l_5="   5) In Depth Python    – 2 Level, Python-Pool (9 Subjects)"
        l_6="   6) Test-Suiten aller Exame prüfen (verify)"
        l_7="   7) Subject-Pools pro Level anzeigen (--list)"
        l_0="   0) Beenden"
        l_timer="  (Verbleibende Zeit wird im Level-Prompt angezeigt, z. B. [L1/4 02:59:26])"
        l_lang="  (Aufgabensprache: ${EXAM_LANG} – wechseln: EXAM_LANG=en|de ./start.sh)"
        l_rep="  (Error-Reports: state/reports/c_exam_errors.md · python_errors.md – werden nach jeder Prüfung aktualisiert)"
        l_choice="  Auswahl: "
    fi
    echo ""
    echo "============================================================"
    echo "${l_title}"
    echo "============================================================"
    echo "${l_1}"
    echo "${l_2}"
    echo "${l_3}"
    echo "${l_4}"
    echo "${l_5}"
    echo "${l_6}"
    echo "${l_7}"
    echo "${l_0}"
    echo "------------------------------------------------------------"
    echo "${l_timer}"
    echo "${l_lang}"
    echo "${l_rep}"
    echo "============================================================"
    printf "${l_choice}"
}

start_exam() {  # $1 = Prüfungs-Verzeichnis (Data/<exam>)
    local dir="$1" name lang_ll T_GCC T_PY
    name="$(basename "$dir")"
    # Zentrale Ablage für den Kandidaten-Code: <repo>/WORK/<exam>.
    # Überschreibbar via Env (z. B. EXAM_WORK_ROOT=/pfad ./start.sh 1).
    export EXAM_WORK_ROOT="${EXAM_WORK_ROOT:-$HERE/WORK/$name}"
    # Tool-Fehlermeldung in der gewählten Sprache
    lang_ll=$(printf '%s' "${EXAM_LANG:-en}" | tr '[:upper:]' '[:lower:]')
    case "$lang_ll" in
        e*) T_GCC="Error: gcc is not installed."
            T_PY="Error: python3 is not installed." ;;
        *)  T_GCC="Fehler: gcc ist nicht installiert."
            T_PY="Fehler: python3 ist nicht installiert." ;;
    esac
    cd "$dir" || return 1
    mkdir -p state
    case "$name" in
        c_exam)
            command -v gcc >/dev/null 2>&1 || { echo "$T_GCC" >&2; return 1; }
            gcc -Wall -Wextra -Werror -O2 -o tester/exam tester/exam.c || return 1
            ./tester/exam "$PWD"
            ;;
        python_basic|python_medium|challenging_python|indepth_python)
            command -v python3 >/dev/null 2>&1 || { echo "$T_PY" >&2; return 1; }
            python3 tester/exam.py "$PWD"
            ;;
        *) echo "Unbekannte Prüfung: $name" >&2; return 1 ;;
    esac
}

# Aktualisiert die Error-Reports nach jeder Prüfung (state/reports/*.md) –
# best effort; die Ereignis-Logs liegen unter state/analytics/.
refresh_reports() {
    command -v python3 >/dev/null 2>&1 || return 0
    python3 "$HERE/tools/error_report.py" --quiet >/dev/null 2>&1 || return 0
    if [ "${EXAM_LANG:-en}" = "en" ]; then
        echo "  📊 Error reports updated: state/reports/c_exam_errors.md · state/reports/python_errors.md"
    else
        echo "  📊 Error-Reports aktualisiert: state/reports/c_exam_errors.md · state/reports/python_errors.md"
    fi
}

verify_all() {
    for d in "$C_DIR" "$PYB_DIR" "$PYM_DIR" "$CHP_DIR" "$INP_DIR"; do
        echo ""
        echo "=== Test-Suite: $(basename "$d")"
        ( cd "$d" && ./run_tests.sh ) | tail -1
    done
}

list_subjects() {
    local d lv s n
    if [ "${EXAM_LANG}" = "en" ]; then
        echo "Subject pools (level → subjects):"
    else
        echo "Subject-Pools (Level → Subjects):"
    fi
    for d in "$C_DIR" "$PYB_DIR" "$PYM_DIR" "$CHP_DIR" "$INP_DIR"; do
        echo ""
        echo "=== $(basename "$d")"
        for lv in "$d"/subjects/level*/; do
            [ -d "$lv" ] || continue
            lv="${lv%/}"
            printf '  %s: ' "$(basename "$lv")"
            n=0
            for s in "$lv"/*/; do
                [ -d "$s" ] || continue
                s="${s%/}"
                if [ "$n" -eq 0 ]; then
                    printf '%s' "$(basename "$s")"
                else
                    printf ', %s' "$(basename "$s")"
                fi
                n=$((n + 1))
            done
            if [ "$n" -eq 0 ]; then
                printf '(leer/empty)'
            fi
            echo ""
        done
    done
}

# Ctrl+C-Rückfrage: im Menü "Wirklich beenden?"; während einer Prüfung läuft
# übernimmt der Prüfungs-Controller die Rückfrage (start.sh-Trap ist dann No-op,
# damit nicht doppelt gefragt wird).
_int_noop() { :; }
_int_handler() {
    echo ""
    if [ "${EXAM_LANG}" = "en" ]; then
        printf '  Really quit? [y/N]: '
    else
        printf '  Wirklich beenden? [j/N]: '
    fi
    IFS= read -r _a || _a=""
    case "$(printf '%s' "${_a:-}" | tr '[:upper:]' '[:lower:]')" in
        j*|y*) exit 0 ;;
    esac
}
trap _int_noop INT

arg="${1:-}"
case "$arg" in
    1) start_exam "$C_DIR"; rc=$?; refresh_reports; exit $rc ;;
    2) start_exam "$PYB_DIR"; rc=$?; refresh_reports; exit $rc ;;
    3) start_exam "$PYM_DIR"; rc=$?; refresh_reports; exit $rc ;;
    4) start_exam "$CHP_DIR"; rc=$?; refresh_reports; exit $rc ;;
    5) start_exam "$INP_DIR"; rc=$?; refresh_reports; exit $rc ;;
    verify) verify_all; exit 0 ;;
    --list|-l|list) list_subjects; exit 0 ;;
    "") ;;
    *)
        if [ "${EXAM_LANG}" = "en" ]; then
            echo "Unknown option: $arg (expected: 1-5, verify, --list)" >&2
        else
            echo "Unbekannte Option: $arg (erwartet: 1-5, verify, --list)" >&2
        fi
        exit 2
        ;;
esac

trap _int_handler INT
while true; do
    menu
    read -r choice
    rc=$?
    if [ "$rc" -ge 129 ]; then
        continue  # Signal unterbrochen (Trap hat gefragt) → Menü neu zeichnen
    fi
    if [ "$rc" -ne 0 ]; then
        break     # EOF → beenden
    fi
    case "$choice" in
        1) trap _int_noop INT; start_exam "$C_DIR"; refresh_reports; trap _int_handler INT ;;
        2) trap _int_noop INT; start_exam "$PYB_DIR"; refresh_reports; trap _int_handler INT ;;
        3) trap _int_noop INT; start_exam "$PYM_DIR"; refresh_reports; trap _int_handler INT ;;
        4) trap _int_noop INT; start_exam "$CHP_DIR"; refresh_reports; trap _int_handler INT ;;
        5) trap _int_noop INT; start_exam "$INP_DIR"; refresh_reports; trap _int_handler INT ;;
        6) verify_all ;;
        7) list_subjects ;;
        0|q|Q) break ;;
        *)
            if [ "${EXAM_LANG}" = "en" ]; then
                echo "  Invalid choice: '$choice'"
            else
                echo "  Ungültige Auswahl: '$choice'"
            fi
            ;;
    esac
done
if [ "${EXAM_LANG}" = "en" ]; then
    echo "Goodbye!"
else
    echo "Auf Wiedersehen!"
fi
#!/usr/bin/env bash
# =========================================================================
# start.sh – Exam-Suite Launcher: Auswahlmenue für alle drei Exame.
#
#   ./start.sh           → interaktives Auswahlmenue
#   ./start.sh 1|2|3     → Prüfung direkt starten (1=C, 2=Py Basic, 3=Py Medium)
#   ./start.sh verify    → Test-Suiten aller Exame fahren (make verify)
#   ./start.sh --list    → alle Subject-Pools pro Level anzeigen
#
# Persistente Einstellungen (optional): ~/.config/exam-tester/config
#   (Shell-Style KEY=VALUE, z. B. EXAM_LANG=en, EXAM_TIME=10800,
#    EXAM_OPEN_EDITOR=0). Env-Variablen gewinnen immer gegen die Datei.
#
# Env-Variablen der Einzel-Prüfungen werden durchgereicht:
#   EXAM_TIME=<sek>, EXAM_CFLAGS="<flags>",
#   EXAM_FORCE_LEVELn=<subject-name> (nur wenn das Subject existiert)
# Aufgabensprache: Beim Start wird interaktiv nach DE/EN gefragt.
#   Ist EXAM_LANG bereits gesetzt (z. B. `EXAM_LANG=en ./start.sh`),
#   entfällt die Frage; ohne echtes Terminal gilt der Standard Deutsch.
# =========================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

C_DIR="$HERE/c_exam"
PYB_DIR="$HERE/python_basic"
PYM_DIR="$HERE/python_medium"

# ---- Persistente Einstellungen (optional) ----------------------------------
# ~/.config/exam-tester/config im Shell-Style KEY=VALUE. Übernommen wird nur,
# was nicht schon als Env-Variable gesetzt ist – Env gewinnt immer.
CONF_FILE="${XDG_CONFIG_HOME:-$HOME/.config}/exam-tester/config"
if [ -f "$CONF_FILE" ]; then
    while IFS='=' read -r cfg_k cfg_v; do
        case "$cfg_k" in
            EXAM_LANG|EXAM_TIME|EXAM_CFLAGS|EXAM_OPEN_EDITOR|EXAM_CLEAR_SCREEN)
                if [ -z "${!cfg_k:-}" ]; then
                    export "$cfg_k=$cfg_v"
                fi
                ;;
        esac
    done < "$CONF_FILE"
fi

# ---- Aufgabensprache (DE/EN) -------------------------------------------------
# Interaktive Auswahl beim Start. Ist EXAM_LANG bereits in der Umgebung gesetzt,
# wird die Frage übersprungen (z. B. für Skripte: EXAM_LANG=en ./start.sh).
# Ohne echtes Terminal (Pipe/Umleitung) gilt einfach der Standard Deutsch.
if [ -z "${EXAM_LANG:-}" ]; then
    if [ -t 0 ]; then
        printf '  Aufgabensprache / Assignment language – [D]eutsch / [E]nglish (Standard: D): '
        IFS= read -r lang_choice || lang_choice=""
        case "$(printf '%s' "${lang_choice:-}" | tr '[:upper:]' '[:lower:]')" in
            e*) EXAM_LANG=en ;;
            *)  EXAM_LANG=de ;;
        esac
    else
        EXAM_LANG=de
    fi
fi
# Auf exakt en|de normalisieren (case-insensitive; e* → en) – so bekommen Menü
# und alle Kindprozesse (start_exam.sh, Prüfungs-Controller, Harnesses) einen
# sauberen Wert.
_ll=$(printf '%s' "${EXAM_LANG:-de}" | tr '[:upper:]' '[:lower:]')
case "$_ll" in
    e*) EXAM_LANG=en ;;
    *)  EXAM_LANG=de ;;
esac
export EXAM_LANG

menu() {
    local l_title l_1 l_2 l_3 l_4 l_5 l_0 l_timer l_lang l_choice
    if [ "${EXAM_LANG}" = "en" ]; then
        l_title="  EXAM SUITE – Please choose an exam:"
        l_1="   1) C Exam         – 4 levels, C pool      (41 subjects)"
        l_2="   2) Python Basic   – 6 levels, Python pool (14 subjects)"
        l_3="   3) Python Medium  – 4 levels, Python pool (7 subjects)"
        l_4="   4) Run all exam test suites (verify)"
        l_5="   5) List subject pools per level (--list)"
        l_0="   0) Quit"
        l_timer="  (Time left is shown in the level prompt, e.g. [L1/4 02:59:26])"
        l_lang="  (Assignment language: ${EXAM_LANG} – change: EXAM_LANG=en|de ./start.sh)"
        l_choice="  Choice: "
    else
        l_title="  EXAM SUITE – Bitte Prüfung wählen:"
        l_1="   1) C Exam         – 4 Level, C-Pool      (41 Subjects)"
        l_2="   2) Python Basic   – 6 Level, Python-Pool (14 Subjects)"
        l_3="   3) Python Medium  – 4 Level, Python-Pool (7 Subjects)"
        l_4="   4) Test-Suiten aller Exame prüfen (verify)"
        l_5="   5) Subject-Pools pro Level anzeigen (--list)"
        l_0="   0) Beenden"
        l_timer="  (Verbleibende Zeit wird im Level-Prompt angezeigt, z. B. [L1/4 02:59:26])"
        l_lang="  (Aufgabensprache: ${EXAM_LANG} – wechseln: EXAM_LANG=en|de ./start.sh)"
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
    echo "${l_0}"
    echo "------------------------------------------------------------"
    echo "${l_timer}"
    echo "${l_lang}"
    echo "============================================================"
    printf "${l_choice}"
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

list_subjects() {
    local d lv s n
    if [ "${EXAM_LANG}" = "en" ]; then
        echo "Subject pools (level → subjects):"
    else
        echo "Subject-Pools (Level → Subjects):"
    fi
    for d in "$C_DIR" "$PYB_DIR" "$PYM_DIR"; do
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

arg="${1:-}"
case "$arg" in
    1) start_exam "$C_DIR"; exit $? ;;
    2) start_exam "$PYB_DIR"; exit $? ;;
    3) start_exam "$PYM_DIR"; exit $? ;;
    verify) verify_all; exit 0 ;;
    --list|-l|list) list_subjects; exit 0 ;;
    "") ;;
    *)
        if [ "${EXAM_LANG}" = "en" ]; then
            echo "Unknown option: $arg (expected: 1, 2, 3, verify, --list)" >&2
        else
            echo "Unbekannte Option: $arg (erwartet: 1, 2, 3, verify, --list)" >&2
        fi
        exit 2
        ;;
esac

while true; do
    menu
    read -r choice || break
    case "$choice" in
        1) start_exam "$C_DIR" ;;
        2) start_exam "$PYB_DIR" ;;
        3) start_exam "$PYM_DIR" ;;
        4) verify_all ;;
        5) list_subjects ;;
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
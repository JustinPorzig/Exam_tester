#!/usr/bin/env bash
# =========================================================================
# start_exam.sh – Einstiegspunkt der Rank-02-C-Prüfungsumgebung.
# Baut den Controller und startet die Prüfung (4 Level, 3h Timer).
# =========================================================================
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# UI-Sprache der Statuszeile/Fehlermeldungen (EXAM_LANG kommt von start.sh; Default: de)
EXAM_LANG="${EXAM_LANG:-de}"
# Case-insensitiv normalisieren: alles, was mit 'e' beginnt, zählt als Englisch.
_ll=$(printf '%s' "$EXAM_LANG" | tr '[:upper:]' '[:lower:]')
case "$_ll" in e*) _lang_en=1 ;; *) _lang_en=0 ;; esac
if [ "$_lang_en" = "1" ]; then
    T_TIMELEFT="⏳ Time left: %02d:%02d:%02d | Level %s/%s graded | Points: %s/100"
    T_WAITING="⏳ Waiting for exam start …"
    T_MISSING="Error: gcc is not installed."
else
    T_TIMELEFT="⏳ Verbleibende Zeit: %02d:%02d:%02d | Level %s/%s bewertet | Punkte: %s/100"
    T_WAITING="⏳ Warte auf Prüfungsstart …"
    T_MISSING="Fehler: gcc ist nicht installiert."
fi

command -v gcc >/dev/null 2>&1 || { echo "$T_MISSING" >&2; exit 1; }

gcc -Wall -Wextra -Werror -O2 -o "$ROOT/tester/exam" "$ROOT/tester/exam.c"
mkdir -p "$ROOT/state"

# ---- Live-Countdown: Statuszeile auf der letzten Terminalzeile -------------
# Läuft automatisch mit der Prüfung (jede Sekunde). Nur bei echtem Terminal
# (TTY); bei Umleitung/Pipe bleibt der Timer still, damit Tests/Logs sauber sind.
timer_loop() {
    trap 'exit 0' INT TERM
    [ -t 1 ] || return 0
    local state="$ROOT/state/exam.state" rows last="" total
    total=$(find "$ROOT/subjects" -maxdepth 1 -type d -name 'level*' 2>/dev/null | wc -l)
    while true; do
        rows=$(tput lines 2>/dev/null || echo 24)
        [ -n "$rows" ] || rows=24
        if [ "$rows" != "$last" ]; then
            printf '\033[1;%dr' $(( rows > 2 ? rows - 1 : 1 ))   # letzte Zeile reservieren
            last="$rows"
        fi
        if [ -f "$state" ]; then
            local start limit score level remain
            start=$(sed -n 1p "$state")
            limit=$(sed -n 2p "$state")
            score=$(sed -n 3p "$state")
            level=$(sed -n 4p "$state")
            remain=$(( start + limit - $(date +%s) ))
            [ "$remain" -gt 0 ] || remain=0
            local status
            status=$(printf "$T_TIMELEFT" $((remain / 3600)) $((remain % 3600 / 60)) $((remain % 60)) "$level" "$total" "$score")
            printf '\033[s\033[%d;1H\033[K%s\033[u' "$rows" "$status"
        else
            printf '\033[s\033[%d;1H\033[K%s\033[u' "$rows" "$T_WAITING"
        fi
        sleep 1
    done
}

timer_loop & TIMER_PID=$!
trap 'kill "$TIMER_PID" 2>/dev/null || true; if [ -t 1 ]; then printf "\033[r\033[%s;1H\033[K" "$(tput lines 2>/dev/null || echo 24)"; fi' EXIT

"$ROOT/tester/exam" "$ROOT"
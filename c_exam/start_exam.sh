#!/usr/bin/env bash
# =========================================================================
# start_exam.sh – Einstiegspunkt der Rank-02-C-Prüfungsumgebung.
# Baut den Controller und startet die Prüfung (4 Level, 3h Timer).
# =========================================================================
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# UI-Sprache der Fehlermeldungen (EXAM_LANG kommt von start.sh; Default: de)
EXAM_LANG="${EXAM_LANG:-de}"
# Case-insensitiv normalisieren: alles, was mit 'e' beginnt, zählt als Englisch.
_ll=$(printf '%s' "$EXAM_LANG" | tr '[:upper:]' '[:lower:]')
case "$_ll" in e*) _lang_en=1 ;; *) _lang_en=0 ;; esac
if [ "$_lang_en" = "1" ]; then
    T_MISSING="Error: gcc is not installed."
else
    T_MISSING="Fehler: gcc ist nicht installiert."
fi

command -v gcc >/dev/null 2>&1 || { echo "$T_MISSING" >&2; exit 1; }

gcc -Wall -Wextra -Werror -O2 -o "$ROOT/tester/exam" "$ROOT/tester/exam.c"
mkdir -p "$ROOT/state"

# Hinweis: Kein Hintergrund-Timer – concurrent stdout-Writes eines
# Background-Prozesses überlagern die Prüfungsausgabe (Zeilen Verschmelzen).
# Die verbleibende Zeit zeigt der Controller selbst im Level-Prompt: [L1/4 ⏱hh:mm:ss]

"$ROOT/tester/exam" "$ROOT"
#!/bin/bash
# run_tests.sh – Test-Suite: alle Harnesses gegen die Referenzen in refs/.
# Aufruf:  ./run_tests.sh   (oder: make verify)
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT" || exit 1

command -v python3 >/dev/null 2>&1 || { echo "Fehler: python3 fehlt." >&2; exit 1; }

pass=0; fail=0; skip=0
for h in $(find subjects -name harness.py | sort); do
    d=$(dirname "$h"); name=$(basename "$d")
    ref="refs/$name.py"
    if [ ! -f "$ref" ]; then
        skip=$((skip+1)); echo "### SKIP: $d (kein refs/$name.py)"; continue
    fi
    if timeout 120 python3 "$h" "$ref" > "/tmp/py_run_$name.log" 2>&1; then
        pass=$((pass+1))
    else
        fail=$((fail+1)); echo "### FAIL: $d"; tail -n 12 "/tmp/py_run_$name.log"
    fi
done
echo "PASS=$pass FAIL=$fail SKIP=$skip"
[ "$fail" -eq 0 ] && [ "$skip" -eq 0 ] && exit 0 || exit 1
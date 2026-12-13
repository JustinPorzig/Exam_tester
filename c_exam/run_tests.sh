#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT" || exit 1
pass=0; fail=0; skip=0
for h in $(find subjects -name harness.c | sort); do
    d=$(dirname "$h"); name=$(basename "$d")
    typ=$(cat "$d/type" 2>/dev/null)
    ref=refs/$name.c
    [ -f "$ref" ] || { skip=$((skip+1)); continue; }
    if [ "$typ" = "program" ]; then
        # Kandidat separates Binary bauen, Harness bekommt Pfad als argv[1]
        gcc -Wall -Wextra -Werror -O2 -o /tmp/cand "$ref" 2>/tmp/cc.log || { fail=$((fail+1)); echo "### CAND-FAIL: $d"; head -6 /tmp/cc.log; continue; }
        gcc -Wall -Wextra -Werror -O2 -I tester -o /tmp/htest "$h" 2>/tmp/cc.log || { fail=$((fail+1)); echo "### HARNESS-FAIL: $d"; head -6 /tmp/cc.log; continue; }
        timeout 120 /tmp/htest /tmp/cand > /tmp/run.log 2>&1
    else
        gcc -Wall -Wextra -Werror -O2 -I tester -o /tmp/htest "$h" "$ref" 2>/tmp/cc.log || { fail=$((fail+1)); echo "### COMPILE-FAIL: $d"; head -6 /tmp/cc.log; continue; }
        timeout 120 /tmp/htest > /tmp/run.log 2>&1
    fi
    if [ $? -eq 0 ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "### FAIL: $d"; tail -12 /tmp/run.log; fi
done
echo "PASS=$pass FAIL=$fail SKIP=$skip"

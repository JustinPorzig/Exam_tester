# =========================================================================
# Makefile – Root-Launcher der Exam-Suite.
#
#   make / make help   → Übersicht
#   make c              → C-Prüfung starten
#   make pybasic        → Python Basic-Prüfung starten
#   make pymedium       → Python Medium-Prüfung starten
#   make challenging    → Challenging Python-Prüfung starten
#   make indepth        → In Depth Python-Prüfung starten
#   make verify         → alle fünf Test-Suiten fahren
#   make reports        → Error-Reports neu erzeugen (state/reports/*.md)
#   make clean          → Prüfungsstände löschen
# =========================================================================
# WORKSPACE-WURZEL. bewusst $(CURDIR) statt $(dir $(abspath …)):
# die Funktionen dir/patsubst sind "Wort"-Funktionen und zerschneiden
# Pfade mit Leerzeichen in einzelne Wörter – hier nicht einsetzbar.
# Aufruf im Repo-Root (oder: make -C <root>).
HERE := $(CURDIR)

.PHONY: help c pybasic pymedium challenging indepth verify reports clean

help:
	@echo "Exam-Suite – bitte wählen:"
	@echo "  make c           C-Prüfung starten (4 Level)"
	@echo "  make pybasic     Python Basic-Prüfung starten"
	@echo "  make pymedium    Python Medium-Prüfung starten"
	@echo "  make challenging  Challenging Python-Prüfung starten"
	@echo "  make indepth      In Depth Python-Prüfung starten"
	@echo "  make verify       alle Test-Suiten fahren"
	@echo "  make reports      Error-Reports neu erzeugen (state/reports/)"
	@echo "  make clean        Prüfungsstände löschen (state/, Tester-Binary)"
	@echo ""
	@echo "Oder interaktiv: ./start.sh   (Menü; ./start.sh --list für Pools)"

c:
	@cd "$(HERE)" && ./start.sh 1

pybasic:
	@cd "$(HERE)" && ./start.sh 2

pymedium:
	@cd "$(HERE)" && ./start.sh 3

challenging:
	@cd "$(HERE)" && ./start.sh 4

indepth:
	@cd "$(HERE)" && ./start.sh 5

verify:
	@for d in Data/c_exam Data/python_basic Data/python_medium Data/challenging_python Data/indepth_python; do \
		echo ""; \
		echo "=== Test-Suite: $$d"; \
		(cd "$(HERE)/$$d" && ./run_tests.sh) | tail -1; \
	done

reports:
	@python3 tools/error_report.py

clean:
	@rm -rf "$(HERE)/Data/c_exam/state" "$(HERE)/Data/python_basic/state" "$(HERE)/Data/python_medium/state" "$(HERE)/Data/challenging_python/state" "$(HERE)/Data/indepth_python/state" "$(HERE)/Data/c_exam/tester/exam"
	@find "$(HERE)" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	@echo "Prüfungsstände gelöscht (state/, Tester-Binary, __pycache__)."
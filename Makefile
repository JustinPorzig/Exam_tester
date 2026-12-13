# =========================================================================
# Makefile – Root-Launcher der Exam-Suite.
#
#   make / make help   → Übersicht
#   make c              → C-Prüfung starten
#   make pybasic        → Python Basic-Prüfung starten
#   make pymedium       → Python Medium-Prüfung starten
#   make verify         → alle drei Test-Suiten fahren
#   make clean          → Prüfungsstände löschen
# =========================================================================
# WORKSPACE-WURZEL. bewusst $(CURDIR) statt $(dir $(abspath …)):
# die Funktionen dir/patsubst sind "Wort"-Funktionen und zerschneiden
# Pfade mit Leerzeichen in einzelne Wörter – hier nicht einsetzbar.
# Aufruf im Repo-Root (oder: make -C <root>).
HERE := $(CURDIR)

.PHONY: help c pybasic pymedium verify clean

help:
	@echo "Exam-Suite – bitte wählen:"
	@echo "  make c         C-Prüfung starten (4 Level)"
	@echo "  make pybasic   Python Basic-Prüfung starten"
	@echo "  make pymedium  Python Medium-Prüfung starten"
	@echo "  make verify    alle Test-Suiten fahren"
	@echo "  make clean     Prüfungsstände löschen (state/, Tester-Binary)"
	@echo ""
	@echo "Oder interaktiv: ./start.sh   (Menü; ./start.sh --list für Pools)"

c:
	@cd "$(HERE)/c_exam" && ./start_exam.sh

pybasic:
	@cd "$(HERE)/python_basic" && ./start_exam.sh

pymedium:
	@cd "$(HERE)/python_medium" && ./start_exam.sh

verify:
	@for d in c_exam python_basic python_medium; do \
		echo ""; \
		echo "=== Test-Suite: $$d"; \
		(cd "$(HERE)/$$d" && ./run_tests.sh) | tail -1; \
	done

clean:
	@rm -rf "$(HERE)/c_exam/state" "$(HERE)/python_basic/state" "$(HERE)/python_medium/state" "$(HERE)/c_exam/tester/exam"
	@find "$(HERE)" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
	@echo "Prüfungsstände gelöscht (state/, Tester-Binary, __pycache__)."
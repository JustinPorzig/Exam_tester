# Makefile – Entwicklungshilfe für die Python-Exam-Prüfungsumgebung.
#
#   make verify   – alle Harnesses gegen refs/*.py laufen lassen
#   make exam     – die Exam-Prüfung starten
#   make clean    – state/ + ../../WORK/python_medium leeren

.PHONY: verify exam clean

verify:
	./run_tests.sh

## Prüfung starten — leitet an den Root-Launcher weiter (start.sh)
exam:
	@cd ../.. && ./start.sh 3

clean:
	rm -rf state ../../WORK/python_medium
	@echo "state/ + ../../WORK/python_medium geleert."
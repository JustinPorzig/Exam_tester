# Makefile – Entwicklungshilfe für die Python-Exam-Prüfungsumgebung.
#
#   make verify   – alle Harnesses gegen refs/*.py laufen lassen
#   make exam     – die Exam-Prüfung starten
#   make clean    – state/ + ../../WORK/python_basic leeren

.PHONY: verify exam clean

verify:
	./run_tests.sh

## Prüfung starten — leitet an den Root-Launcher weiter (start.sh)
exam:
	@cd ../.. && ./start.sh 2

clean:
	rm -rf state ../../WORK/python_basic
	@echo "state/ + ../../WORK/python_basic geleert."
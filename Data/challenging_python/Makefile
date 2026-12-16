# Makefile – Entwicklungshilfe für die Challenging Python-Prüfungsumgebung.
#
#   make verify   – alle Harnesses gegen refs/*.py laufen lassen
#   make exam     – die Exam-Prüfung starten
#   make clean    – state/ + ../../WORK/challenging_python leeren

.PHONY: verify exam clean

verify:
	./run_tests.sh

## Prüfung starten — leitet an den Root-Launcher weiter (start.sh)
exam:
	@cd ../.. && ./start.sh 4

clean:
	rm -rf state ../../WORK/challenging_python
	@echo "state/ + ../../WORK/challenging_python geleert."
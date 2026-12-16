# Makefile – Entwicklungshilfe für die In Depth Python-Prüfungsumgebung.
#
#   make verify   – alle Harnesses gegen refs/*.py laufen lassen
#   make exam     – die Exam-Prüfung starten
#   make clean    – state/ + ../../WORK/indepth_python leeren

.PHONY: verify exam clean

verify:
	./run_tests.sh

## Prüfung starten — leitet an den Root-Launcher weiter (start.sh)
exam:
	@cd ../.. && ./start.sh 5

clean:
	rm -rf state ../../WORK/indepth_python
	@echo "state/ + ../../WORK/indepth_python geleert."
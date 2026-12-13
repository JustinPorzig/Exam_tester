# Makefile – Entwicklungshilfe für die Python-Exam-Prüfungsumgebung.
#
#   make verify   – alle Harnesses gegen refs/*.py laufen lassen
#   make exam     – die Exam-Prüfung starten
#   make clean    – state/ leeren

.PHONY: verify exam clean

verify:
	./run_tests.sh

exam:
	./start_exam.sh


clean:
	rm -rf state
	@echo "state/ geleert."
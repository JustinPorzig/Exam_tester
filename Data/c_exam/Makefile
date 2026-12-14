.PHONY: verify exam clean

## Komplette Test-Suite der 42 Subjects fahren (refs-Lösungen müssen grün sein)
verify:
	./run_tests.sh

## Prüfung starten (4 Level, Timer, Bewertung) — leitet an den Root-Launcher weiter (start.sh)
exam:
	@cd ../.. && ./start.sh 1

## Arbeitsstände / Ergebnisse zurücksetzen (state/ + zentrale Ablage ../../WORK/c_exam)
clean:
	rm -rf state ../../WORK/c_exam
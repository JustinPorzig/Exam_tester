# tools/ – Generierung der Suiten challenging_python & indepth_python

Die beiden 42exam.net-Suiten `Data/challenging_python` (Rank 05) und
`Data/indepth_python` (Rank 06) werden **datengesteuert** erzeugt:

| Datei | Zweck |
|---|---|
| `scrape_42exam.py` | Lädt die aktuellen Subject-Definitionen von `https://rank05.42exam.net/js/data.js` bzw. `rank06.…` und schreibt sie als `data/rankNN.json`. |
| `data/rank05.json`, `data/rank06.json` | Gescrapter Snapshot (Stand 2026-12): Rank 05 = 9 Subjects, Rank 06 = 9 Subjects. |
| `harness_extra.py` | Handgepflegte, zusätzlich geprüfte Testfälle pro Subject (wird in die generierten `harness.py` eingebaut). |
| `gen_exams.py` | Erzeugt aus den JSONs + `harness_extra.py` die kompletten Suiten: `subjects/levelN/<name>/{assignment_en,assignment_de,type,candidate_file,harness.py}`, `tester/{exam.py,testlib.py}`, `run_tests.sh`, `Makefile`. Idempotent – mehrfach ausführbar. |

## Regeneration

```sh
# 1) (optional) Site-Daten aktualisieren – nur wenn die Seite sich ändert:
python3 tools/scrape_42exam.py

# 2) Suiten neu erzeugen:
python3 tools/gen_exams.py

# 3) Prüfen:
make verify
```

## Wichtig / limitations

- **refs/ werden NICHT generiert** – die 18 Referenzlösungen
  (`Data/challenging_python/refs/`, `Data/indepth_python/refs/`) sind
  handgeschrieben und überleben die Regeneration.
- **Neue Subjects** (die Seite wächst; z. B. tauchte Ende 2026 ein
  9. Rank-05-Subject `py_union_find_class` auf) erzeugen ohne Pflege nur
  einen kaputten Harness. Sobald ein neues Subject gescrappt wird, muss
  in `gen_exams.py` eingetragen werden: `FUNC_NAMES` (Namensvarianten),
  ggf. `CLASS_BASED` / `TWO_FUNC` / `SORT_OUT`, in `harness_extra.py`
  zusätzliche Testfälle – plus eine handgeschriebene Referenz in `refs/`.
- Subjects mit Site-Flag `unverified: true` (z. B. `py_union_find_class`,
  Rank 05) sind Aufträge, deren Signatur die Seite selbst noch nicht bestätigt
  hat („pending confirmation"). Harnesses prüfen solche Subjects nur gegen die
  Invarianten, die die Site-Beispiele belegen (bei `py_union_find_class`:
  konstruktionsloser Aufruf `UnionFind()`, `connected` → bool; der Rückgabewert
  von `union` bleibt bewusst ungeprüft).
- `gen_exams.py` patcht `Data/python_basic/tester/testlib.py` und
  `Data/python_medium/tester/testlib.py` (ergänzt `run_examples_ns` und
  `sort_lists` in `check()`); der Patch ist idempotent (Anker-Checks).

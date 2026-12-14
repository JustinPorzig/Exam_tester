"""Referenzlösung: py_package_dependency_resolver (Rank 04, Level 3).

Verbotene Funktion graphlib.TopologicalSorter wird bewusst NICHT verwendet –
eigenes Kahn-Verfahren mit deterministischer, alphabetischer Reihenfolge
(wenn mehrere Pakete installierbar sind, wird alphabetisch aufgerufen;
Zyklus → leere Liste).
"""


def package_dependency_resolver(packages):
    if not packages:
        return []
    keys = list(packages.keys())
    indeg = {k: 0 for k in keys}
    dependents = {k: [] for k in keys}
    for k in keys:
        # Nur Abhängigkeiten, die selbst bekannte Pakete sind, zählen mit.
        deps = {dep for dep in (packages.get(k) or []) if dep in packages}
        indeg[k] = len(deps)
        for dep in deps:
            dependents[dep].append(k)

    result = []
    placed = set()
    current = sorted(k for k in keys if indeg[k] == 0)
    while current:
        for k in current:
            result.append(k)
            placed.add(k)
        for k in current:
            for dependent in dependents[k]:
                indeg[dependent] -= 1
        current = sorted(k for k in keys
                         if indeg[k] == 0 and k not in placed)

    if len(result) != len(keys):
        return []  # Zyklische Abhängigkeiten
    return result
"""Referenzlösung: py_cryptic_sorter (Rank 03, Level 1).

Sortiert stabil nach (Länge, Groß-/Kleinschreibung-ignorierende Lexiko-,
Anzahl Vokale). Bewusst OHNE sorted()/.sort() – maneller Insertion-Sort,
damit die Referenz auch dann legal bleibt, wenn die Aufgabe es verbietet.
"""


def _vowel_count(s):
    return sum(1 for c in s if c.lower() in "aeiou")


def cryptic_sorter(strings):
    def key(s):
        return (len(s), s.lower(), _vowel_count(s))

    result = list(strings)
    # Insertion-Sort: stabil, damit gleiche Schlüssel Eingabereihenfolge behalten
    for i in range(1, len(result)):
        cur = result[i]
        j = i - 1
        while j >= 0 and key(result[j]) > key(cur):
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = cur
    return result
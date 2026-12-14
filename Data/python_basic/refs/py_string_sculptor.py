"""Referenzlösung: py_string_sculptor (Rank 03, Level 5)."""


def string_sculptor(text):
    """Alternierende Groß-/Kleinschreibung der Buchstaben (erste klein, zweite groß);
    Nicht-Buchstaben bleiben unverändert und werden nicht mitgezählt."""
    out = []
    idx = 0
    for ch in text:
        if ch.isalpha():
            out.append(ch.lower() if idx % 2 == 0 else ch.upper())
            idx += 1
        else:
            out.append(ch)
    return "".join(out)
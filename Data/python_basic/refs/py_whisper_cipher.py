"""Referenzlösung: py_whisper_cipher (Rank 03, Level 6)."""


def whisper_cipher(text, shift):
    """Caesar-Verschiebung; Groß-/Kleinschreibung bleibt erhalten,
    Nicht-Buchstaben unverändert, shift darf negativ sein (Modulo 26)."""
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - ord("a") + shift) % 26 + ord("a")))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - ord("A") + shift) % 26 + ord("A")))
        else:
            out.append(ch)
    return "".join(out)
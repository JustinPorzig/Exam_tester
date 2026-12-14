"""Referenzlösung: py_number_base_converter (Rank 03, Level 3)."""

DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def number_base_converter(number, from_base, to_base):
    """Konvertiert eine Ziffernfolge zwischen Basen 2..36; 'ERROR' bei Ungültigem."""
    if not (2 <= from_base <= 36) or not (2 <= to_base <= 36):
        return "ERROR"
    n = 0
    for ch in number:
        idx = DIGITS.find(ch.upper())
        if idx < 0 or idx >= from_base:
            return "ERROR"
        n = n * from_base + idx
    if n == 0:
        return "0"
    out = []
    while n > 0:
        out.append(DIGITS[n % to_base])
        n //= to_base
    return "".join(reversed(out))
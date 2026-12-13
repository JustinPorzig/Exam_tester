"""Referenzlösung: py_echo_validator (Rank 03, Level 2)."""


def echo_validator(text):
    """Palindrom-Check: nur alphabetische Zeichen,_case-ungefähr, leer → False."""
    filtered = [c.lower() for c in text if c.isalpha()]
    if not filtered:
        return False
    return filtered == filtered[::-1]
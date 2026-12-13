"""Referenzlösung: py_bracket_validator (Rank 03, Level 1)."""


def bracket_validator(s):
    """Prüft, ob ()[]{} korrekt gepaart und geschachtelt sind."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack
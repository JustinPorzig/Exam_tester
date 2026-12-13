"""Referenzlösung: py_pattern_tracker (Rank 03, Level 3)."""


def pattern_tracker(text):
    """Zählt benachpaarte Ziffern Paare, bei denen zweite == erste + 1."""
    count = 0
    for i in range(len(text) - 1):
        a, b = text[i], text[i + 1]
        if a.isdigit() and b.isdigit() and int(b) == int(a) + 1:
            count += 1
    return count
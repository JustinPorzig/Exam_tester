"""Referenzlösung: py_prism_detector (Rank 05, Level 2)."""

_DIRECTIONS = (
    ((0, 1), "H"), ((0, -1), "H-"), ((1, 0), "V"), ((-1, 0), "V-"),
    ((1, 1), "D1"), ((-1, -1), "D1-"), ((1, -1), "D2"), ((-1, 1), "D2-"),
)


def prism_detector(grid, pattern):
    """Sucht pattern in allen 8 Richtungen; liefert (row, col, code) je
    Erstzeichen-Match. Leeres grid oder pattern → []."""
    if not grid or not pattern:
        return []
    results = []
    for r in range(len(grid)):
        row = grid[r]
        for c in range(len(row)):
            if row[c] != pattern[0]:
                continue
            for (dr, dc), code in _DIRECTIONS:
                ok = True
                for k in range(1, len(pattern)):
                    rr, cc = r + dr * k, c + dc * k
                    if not (0 <= rr < len(grid)) or not (0 <= cc < len(grid[rr])):
                        ok = False
                        break
                    if grid[rr][cc] != pattern[k]:
                        ok = False
                        break
                if ok:
                    results.append((r, c, code))
    return results
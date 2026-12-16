"""Referenzlösung: py_island_matrix_counter (Rank 05, Level 2)."""


def island_matrix_counter(matrix):
    """Zählt 4-connected '1'-Inseln (DFS mit explizitem Stack);
    unregelmäßige Zeilenlängen werden toleriert."""
    if not matrix:
        return 0
    rows = len(matrix)
    seen = [[False] * len(matrix[r]) for r in range(rows)]
    count = 0
    for r in range(rows):
        for c in range(len(matrix[r])):
            if matrix[r][c] != "1" or seen[r][c]:
                continue
            count += 1
            stack = [(r, c)]
            while stack:
                cr, cc = stack.pop()
                if not (0 <= cr < rows and 0 <= cc < len(matrix[cr])):
                    continue
                if matrix[cr][cc] != "1" or seen[cr][cc]:
                    continue
                seen[cr][cc] = True
                stack.extend([(cr + 1, cc), (cr - 1, cc),
                              (cr, cc + 1), (cr, cc - 1)])
    return count
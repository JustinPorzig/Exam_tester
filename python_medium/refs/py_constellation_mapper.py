"""Referenzlösung: py_constellation_mapper (Rank 04, Level 1)."""


def constellation_mapper(stars, dim):
    """Zeichnet Sterne (row, col) in ein dim×dim-Raster aus '.'-Zeilen.

    Koordinaten außerhalb des Rasters (auch negative) werden ignoriert.
    """
    grid = [["."] * dim for _ in range(dim)]
    for star in stars:
        row, col = star[0], star[1]
        if 0 <= row < dim and 0 <= col < dim:
            grid[row][col] = "*"
    return ["".join(row) for row in grid]
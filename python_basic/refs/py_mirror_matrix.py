"""Referenzlösung: py_mirror_matrix (Rank 03, Level 2)."""


def mirror_matrix(matrix):
    """Gibt eine neue Matrix zurück, deren Zeilen gespiegelt sind.

    Die Originalmatrix bleibt unverändert (neue Listen werden angelegt).
    """
    return [list(reversed(row)) for row in matrix]
"""Referenzlösung: py_palindrome_partitioner (Rank 04, Level 3).

Minimaler Palindrom-Partitionierungs-Schnitt (DP, O(n²)).
"""


def palindrome_partitioner(s):
    n = len(s)
    if n <= 1:
        return 0
    # is_pal[i][j] = s[i..j] ist Palindrom
    is_pal = [[False] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):
        for j in range(i, n):
            if s[i] == s[j] and (j - i < 2 or is_pal[i + 1][j - 1]):
                is_pal[i][j] = True
    # cuts[i] = minimale Schnitte für s[:i]
    cuts = [0] * n
    for i in range(n):
        if is_pal[0][i]:
            cuts[i] = 0
        else:
            cuts[i] = cuts[i - 1] + 1
            for j in range(1, i + 1):
                if is_pal[j][i] and cuts[j - 1] + 1 < cuts[i]:
                    cuts[i] = cuts[j - 1] + 1
    return cuts[n - 1]
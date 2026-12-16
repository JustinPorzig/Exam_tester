"""Referenzlösung: pack_strings (Rank 06, Level 1)."""


def pack(strs):
    """Längenpräfix-Schema ohne Trennzeichen-Ambiguität:
    jede Zeichenkette als '<len>:<value>' hintereinandergehängt."""
    out = []
    for s in strs:
        out.append(str(len(s)))
        out.append(":")
        out.append(s)
    return "".join(out)


def unpack(s):
    """Liest das Längenpräfix-Schema sequenziell wieder aus."""
    result = []
    pos = 0
    total = len(s)
    while pos < total:
        colon = s.index(":", pos)
        count = int(s[pos:colon])
        result.append(s[colon + 1:colon + 1 + count])
        pos = colon + 1 + count
    return result
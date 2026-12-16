"""Referenzlösung: py_compress_decompress (Rank 05, Level 1)."""


def compress(s):
    """Run-Length-Kompression: Anzahl nur bei Läufen > 1 anhängen."""
    if not s:
        return ""
    out = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        n = j - i
        out.append(s[i] if n == 1 else s[i] + str(n))
        i = j
    return "".join(out)


def decompress(s):
    """Entpackt einen RLE-String; ohne Zahl folgt genau 1 Zeichen."""
    if not s:
        return ""
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        i += 1
        num = ""
        while i < len(s) and s[i].isdigit():
            num += s[i]
            i += 1
        out.append(ch * (int(num) if num else 1))
    return "".join(out)
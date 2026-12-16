"""Referenzlösung: py_nebular_compressor (Rank 05, Level 1)."""


def py_nebular_compressor(action, data):
    """RLE nach Wahl (compress/decompress); unbekannte action → 'Error'.
    Beim Komprimieren werden höchstens 9 Zeichen pro Chunk gestapelt."""
    if action == "compress":
        if not data:
            return ""
        out = []
        i = 0
        while i < len(data):
            j = i
            while j < len(data) and data[j] == data[i] and j - i < 9:
                j += 1
            n = j - i
            out.append(data[i] if n == 1 else data[i] + str(n))
            i = j
        return "".join(out)
    if action == "decompress":
        if not data:
            return ""
        out = []
        i = 0
        while i < len(data):
            ch = data[i]
            i += 1
            num = ""
            while i < len(data) and data[i].isdigit():
                num += data[i]
                i += 1
            out.append(ch * (int(num) if num else 1))
        return "".join(out)
    return "Error"
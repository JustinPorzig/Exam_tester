"""Referenzlösung: trie_autocomplete (Rank 06, Level 1)."""


def trie_autocomplete(words, prefix):
    """Baut einen Trie und liefert alle Wörter mit dem gegebenen Präfix,
    sortiert. Präfix passt auf kein Wort → []."""
    root = {}
    for w in words:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node["$"] = True
    node = root
    for ch in prefix:
        if ch not in node:
            return []
        node = node[ch]
    out = []

    def dfs(n, path):
        if "$" in n:
            out.append(path)
        for ch in sorted(n):
            if ch != "$":
                dfs(n[ch], path + ch)

    dfs(node, prefix)
    return sorted(out)
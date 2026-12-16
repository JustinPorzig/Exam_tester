"""Referenzlösung: py_graph_cycle_detector (Rank 05, Level 1)."""


def py_graph_cycle_detector(graph):
    """DFS mit Färbung (0=weiß, 1=grau, 2=schwarz): Rückwärtskante auf
    grauen Knoten ⇒ Zyklus. Nicht in der Nachbarschaftsliste deklarierte
    Knoten werden automatisch ergänzt."""
    nodes = set(graph)
    for nbrs in graph.values():
        nodes.update(nbrs)
    color = {n: 0 for n in nodes}

    def has_cycle(u):
        color[u] = 1
        for v in graph.get(u, []):
            if color.get(v, 0) == 1:
                return True
            if color.get(v, 0) == 0 and has_cycle(v):
                return True
        color[u] = 2
        return False

    for n in sorted(nodes):
        if color[n] == 0 and has_cycle(n):
            return True
    return False
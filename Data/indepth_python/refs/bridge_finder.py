"""Referenzlösung: bridge_finder (Rank 06, Level 2)."""


def bridge_finder(graph):
    """Tarjan (iterativ, ohne Rekursionslimit): Kante (u,v) ist Brücke,
    wenn low[v] > disc[u]. Rückgabe sortiert als (min, max)-Tupel."""
    disc = {}
    low = {}
    parent = {}
    bridges = []
    timer = 0
    for start in sorted(graph):
        if start in disc:
            continue
        parent[start] = None
        disc[start] = low[start] = timer
        timer += 1
        stack = [(start, iter(graph.get(start, [])))]
        while stack:
            u, it = stack[-1]
            pushed = False
            for v in it:
                if v not in disc:
                    parent[v] = u
                    disc[v] = low[v] = timer
                    timer += 1
                    stack.append((v, iter(graph.get(v, []))))
                    pushed = True
                    break
                elif v != parent[u]:
                    low[u] = min(low[u], disc[v])
            if not pushed:
                stack.pop()
                p = parent[u]
                if p is not None:
                    low[p] = min(low[p], low[u])
                    if low[u] > disc[p]:
                        bridges.append((min(u, p), max(u, p)))
    return sorted(bridges)
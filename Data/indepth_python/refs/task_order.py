"""Referenzlösung: task_order (Rank 06, Level 1)."""
import heapq


def task_order(n, prereqs):
    """Kahn-Algorithmus mit Min-Heap (deterministische, lexicographische
    Reihenfolge). Präfix-Paar [a, b]: a benötigt b. Zyklus → []."""
    indeg = [0] * n
    adj = [[] for _ in range(n)]
    for a, b in prereqs:
        adj[b].append(a)
        indeg[a] += 1
    heap = [i for i in range(n) if indeg[i] == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)
    return order if len(order) == n else []
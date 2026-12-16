"""Referenzlösung: min_heap (Rank 06, Level 2)."""


class MinHeap:
    """Binärer Min-Heap als Liste (ohne heapq): push/pop/peek/size.
    Leer-Pop und -Peek liefern None."""

    def __init__(self):
        self._a = []

    def push(self, val):
        a = self._a
        a.append(val)
        i = len(a) - 1
        while i > 0:
            p = (i - 1) // 2
            if a[i] < a[p]:
                a[i], a[p] = a[p], a[i]
                i = p
            else:
                break

    def pop(self):
        a = self._a
        if not a:
            return None
        top = a[0]
        last = a.pop()
        if a:
            a[0] = last
            i = 0
            n = len(a)
            while True:
                left, right = 2 * i + 1, 2 * i + 2
                smallest = i
                if left < n and a[left] < a[smallest]:
                    smallest = left
                if right < n and a[right] < a[smallest]:
                    smallest = right
                if smallest == i:
                    break
                a[i], a[smallest] = a[smallest], a[i]
                i = smallest
        return top

    def peek(self):
        return self._a[0] if self._a else None

    def size(self):
        return len(self._a)
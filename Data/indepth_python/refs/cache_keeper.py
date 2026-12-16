"""Referenzlösung: cache_keeper (Rank 06, Level 2)."""


class CacheKeeper:
    """LRU-Cache mit fester Kapazität; Miss liefert -1.
    ohne collections.OrderedDict (>Liste + Dict>."""

    def __init__(self, capacity):
        self._cap = capacity
        self._data = {}
        self._order = []  # am wenigsten zuletzt verwendet zuerst

    def _touch(self, key):
        self._order.remove(key)
        self._order.append(key)

    def get(self, key):
        if key not in self._data:
            return -1
        self._touch(key)
        return self._data[key]

    def put(self, key, value):
        if key in self._data:
            self._data[key] = value
            self._touch(key)
            return
        if self._cap > 0 and len(self._data) >= self._cap:
            del self._data[self._order.pop(0)]
        self._data[key] = value
        self._order.append(key)
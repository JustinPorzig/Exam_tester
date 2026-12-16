"""Referenzlösung: py_word_ladder (Rank 05, Level 3)."""
import string
from collections import deque


def word_ladder(start, end, sentence):
    """BFS über Ein-Zeichen-Transformationen; zählt Wörter der kürzesten
    Leiter (inkl. start und end). end fehlt in sentence → 0."""
    words = set(sentence)
    if end not in words:
        return 0
    queue = deque([(start, 1)])
    seen = {start}
    while queue:
        word, n = queue.popleft()
        if word == end:
            return n
        for i in range(len(word)):
            for ch in string.ascii_lowercase:
                if ch == word[i]:
                    continue
                cand = word[:i] + ch + word[i + 1:]
                if cand in words and cand not in seen:
                    seen.add(cand)
                    queue.append((cand, n + 1))
    return 0
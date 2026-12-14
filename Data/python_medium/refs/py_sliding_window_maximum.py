"""Referenzlösung: py_sliding_window_maximum (Rank 04, Level 4).

Monotone Deque (fallend), O(n).
"""
from collections import deque


def sliding_window_maximum(nums, k):
    n = len(nums)
    if k <= 0 or k > n or n == 0:
        return []
    dq = deque()  # Indizes, Wertemonoton fallend
    result = []
    for i, v in enumerate(nums):
        while dq and nums[dq[-1]] <= v:
            dq.pop()
        dq.append(i)
        if dq[0] == i - k:
            dq.popleft()
        if i >= k - 1:
            result.append(nums[dq[0]])
    return result
"""Shared: Wilson and Newcombe intervals, the verdict on two batches, its exact power, runs needed."""

from math import sqrt

import numpy as np
from scipy import stats

B = stats.binom
z = stats.norm.ppf(0.975)


def wil(k, n):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / 2 / n) / d
    h = z * sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return max(0, c - h), min(1, c + h)


def sk(a, b, n):
    p = (a + b) / 2 / n
    d = abs(a - b)
    pm = B.pmf(np.arange(n + 1), n, p)
    c = np.array([pm[: n + 1 - j] @ pm[j:] for j in range(d)]) if d else np.array([])
    return 1.0 if d == 0 else 1 - (c[0] + 2 * c[1:].sum())


def newc(a, b, n):
    p1, p2 = a / n, b / n
    l1, u1 = wil(a, n)
    l2, u2 = wil(b, n)
    d = p2 - p1
    return d - sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), d + sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2)


def nform(p1, p2, power=0.8):
    pb = (p1 + p2) / 2
    zb = stats.norm.ppf(power)
    return (
        (z * sqrt(2 * pb * (1 - pb)) + zb * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) / (p1 - p2)
    ) ** 2


def cc(n, d):
    return n / 4 * (1 + sqrt(1 + 4 / (n * d))) ** 2


# exact power under SK
def rej(n):
    R = np.zeros((n + 1, n + 1), bool)
    for s in range(0, 2 * n + 1):
        p = s / 2 / n
        pm = B.pmf(np.arange(n + 1), n, p)
        # dist of |diff|
        f = np.convolve(pm, pm[::-1])  # index n + diff
        lo = max(0, s - n)
        hi = min(n, s)
        c = np.cumsum(f[n:])  # P(0<=D<=j)
        for a in range(lo, hi + 1):
            b = s - a
            d = abs(a - b)
            if d == 0:
                continue
            tail = 2 * f[n + d :].sum()
            if tail <= 0.05:
                R[a, b] = True
    return R


def power(R, n, p1, p2):
    a = B.pmf(np.arange(n + 1), n, p1)
    b = B.pmf(np.arange(n + 1), n, p2)
    return a @ R @ b

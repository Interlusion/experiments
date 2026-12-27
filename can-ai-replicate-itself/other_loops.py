"""Loops with other sizes and other numbers of instructions."""

from loop import show, start, step


def make(k, gene, arm=5, gap=3, x0=0):
    """ring of side k (core 1..k), gene as string of signals, first at the junction"""
    core = []
    # path backwards from the junction (k,k): leftwards along the bottom, up the left side, right along the top, down the right
    p = (
        [(x, k) for x in range(k, 0, -1)]
        + [(1, y) for y in range(k - 1, 0, -1)]
        + [(x, 1) for x in range(2, k + 1)]
        + [(k, y) for y in range(2, k)]
    )
    assert len(p) == 4 * (k - 1)
    g = {}
    armc = [(x, k) for x in range(k + 1, k + 1 + arm)]
    allc = p + armc
    for x, y in allc:
        g[(x, y)] = 1
    s = set(allc)
    for x, y in allc:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in s:
                g[q] = 2
    if gap * len(gene) > len(p) + 1:
        return None
    for i, c in enumerate(gene):
        g[p[i * gap]] = int(c)
        if i * gap + 1 < len(p):
            g[p[i * gap + 1]] = 0
    return {q: v for q, v in g.items() if v}


if __name__ == "__main__":
    a = make(8, "77777744")
    print("generator reproduces the start", a == start())
    for k, gene in [
        (8, "7777744"),
        (8, "777777744"),
        (9, "777777744"),
        (9, "77777744"),
        (7, "7777744"),
        (6, "777744"),
        (10, "7777777744"),
        (8, "777744"),
    ]:
        g = make(k, gene)
        if g is None:
            print(k, gene, "does not fit")
            continue
        miss = []
        n0 = len(g)
        for t in range(1, 241):
            g = step(g, miss)
        print("\nside", k, "gene", gene, "cells", n0, "missing", len(miss))
        print(show(g))

"""Langton's loop: check the rule table against the paper, then run it."""

import re
from pathlib import Path

TABLE = Path(__file__).parent / "data" / "Langtons-Loops.table"


def table():
    r = {}
    for l in open(TABLE):
        l = l.strip()
        if re.fullmatch(r"\d{6}", l):
            r[l[:5]] = int(l[5])
    return r


def rots(k):
    return [k[0] + k[1:][i:] + k[1:][:i] for i in range(4)]


RULES = table()
T = {}
for k, v in RULES.items():
    for q in rots(k):
        assert T.get(q, v) == v, (k, q)
        T[q] = v
START = """
.22222222.
2170140142
2022222202
272....212
212....212
202....212
272....212
21222222122222
207107107111112
.2222222222222.
""".strip("\n").split("\n")


def start():
    g = {}
    for y, row in enumerate(START):
        for x, c in enumerate(row):
            if c not in ".0":
                g[(x, y)] = int(c)
    return g


def step(g, miss=None):
    cand = set()
    for x, y in g:
        cand |= {(x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}
    n = {}
    for x, y in cand:
        k = "".join(
            str(g.get(p, 0)) for p in ((x, y), (x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y))
        )
        if k in T:
            v = T[k]
        else:
            v = int(k[0])
            if miss is not None:
                miss.append(k)
        if v:
            n[(x, y)] = v
    return n


def show(g):
    xs = [p[0] for p in g]
    ys = [p[1] for p in g]
    return "\n".join(
        "".join(str(g[(x, y)]) if (x, y) in g else "." for x in range(min(xs), max(xs) + 1))
        for y in range(min(ys), max(ys) + 1)
    )


if __name__ == "__main__":
    print("rules", len(RULES), "expanded", len(T))
    g = start()
    print("t0 nonzero cells", len(g), "non-dot chars", sum(c != "." for r in START for c in r))
    miss = []
    for t in range(1, 152):
        g = step(g, miss)
        if t in (35, 70, 105, 120, 124, 128, 134, 151):
            print("\nt", t, "cells", len(g))
            print(show(g))
    print("undefined neighbourhoods hit in 151 steps:", len(miss))

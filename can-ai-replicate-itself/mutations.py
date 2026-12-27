"""Every cell of the loop changed to every other state: which loops still have an exact daughter?"""

from collections import Counter

from loop import START, start, step

S = start()
cells = [(x, y) for y, r in enumerate(START) for x, c in enumerate(r) if c != "."]
kind = {}
for x, y in cells:
    c = S.get((x, y), 0)
    kind[(x, y)] = "wall" if c == 2 else "core"


def rel(g, dx):
    return {(x - dx, y): v for (x, y), v in g.items()}


def child_ok(g):  # exact copy, 13 to the right?
    return {p: v for p, v in rel(g, 13).items() if p[0] >= 0 and p[1] >= 0}


# find offset
g = S
for t in range(151):
    g = step(g)
for dx in range(5, 20):
    if all(g.get((x + dx, y), 0) == v for (x, y), v in S.items()):
        print("daughter offset", dx)
        D = dx


def outcome(p, v):
    g = dict(S)
    if v:
        g[p] = v
    else:
        g.pop(p, None)
    miss = []
    for t in range(151):
        g = step(g, miss)
    exact = all(g.get((x + D, y), 0) == S.get((x, y), 0) for (x, y) in cells)
    return exact, len(miss), len(g)


C = Counter()
ok = []
for p in cells:
    for v in range(8):
        if v == S.get(p, 0):
            continue
        e, m, n = outcome(p, v)
        C[(kind[p], e, m > 0)] += 1
        if e:
            ok.append((p, S.get(p, 0), v, m, n))
print(C)
print(ok)

"""One instruction of the loop deleted: the cord never breaks."""

from loop import T, show, start

S = start()


def run(g, n, zero=False, snap=()):
    out = {}
    for t in range(n + 1):
        if t in snap:
            out[t] = g
        h = {}
        cand = set()
        for x, y in g:
            cand |= {(x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}
        for x, y in cand:
            k = "".join(
                str(g.get(p, 0)) for p in ((x, y), (x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y))
            )
            v = T.get(k, 0 if zero else int(k[0]))
            if v:
                h[(x, y)] = v
        g = h
    return out


sigs = {
    (1, 3): (1, 2),
    (1, 6): (1, 5),
    (2, 1): (3, 1),
    (2, 8): (1, 8),
    (5, 8): (4, 8),
    (8, 8): (7, 8),
}
shape = lambda g: {p: (v if v == 2 else 1) for p, v in g.items()}
for p, q in sigs.items():
    g = dict(S)
    g[p] = 1
    g[q] = 1
    for z in (False, True):
        o = run(g, 900, z, range(0, 901))

        # last step at which bounding box / wall set changes
        def bbox(g):
            xs = [a for a, b in g]
            ys = [b for a, b in g]
            return min(xs), max(xs), min(ys), max(ys)

        bb = [bbox(o[t]) for t in range(901)]
        last = max([t for t in range(1, 901) if bb[t] != bb[t - 1]] or [0])
        # state periodic?
        per = next((k for k in range(1, 60) if o[900 - k] == o[900]), None)
        firstper = None
        if per:
            t = 900
            while t - per >= 0 and o[t - per] == o[t]:
                t -= 1
            firstper = t - per + 1
        print(
            p,
            "zero" if z else "keep",
            "bbox last change",
            last,
            bb[-1],
            "period",
            per,
            "from step",
            firstper,
        )
g = dict(S)
g[(8, 8)] = 1
g[(7, 8)] = 1
o = run(g, 400, False, (110, 118, 120, 124, 128, 132, 140, 151, 200))
for t in o:
    print(t)
    print(show(o[t]))

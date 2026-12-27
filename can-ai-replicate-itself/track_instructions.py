"""Follows every instruction of the loop from step to step."""

from loop import start, step

g = start()
SIG = (4, 5, 6, 7)
ids = {p: ("P%d" % i) for i, p in enumerate(sorted(q for q, v in g.items() if v in SIG))}
log = []
n = 0
val = {}
for t in range(0, 151):
    h = step(g)
    new = {}
    succ = {}
    for p, v in h.items():
        if v not in SIG:
            continue
        x, y = p
        nb = [q for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in ids]
        same = [q for q in nb if g[q] == v]
        src = (same or nb or [p if p in ids else None])[0]
        if p in ids and g[p] == v and not same:
            src = p
        if src is None:
            new[p] = "?%d" % t
            log.append((t + 1, "born", p, v))
            continue
        succ.setdefault(src, []).append((p, v))
    for s, l in succ.items():
        for i, (p, v) in enumerate(l):
            if v != g[s]:
                log.append((t + 1, "changed", ids[s], s, g[s], "->", p, v))
            new[p] = ids[s] if i == 0 or len(l) == 1 else ids[s]
        if len(l) > 1:
            # name the arm copy
            armp = max(l, key=lambda a: a[0][0])
            n += 1
            new[armp[0]] = "A%d" % n
            log.append(
                (
                    t + 1,
                    "split",
                    ids[s],
                    g[s],
                    "at",
                    s,
                    "to",
                    [a[0] for a in l],
                    "arm copy",
                    "A%d" % n,
                )
            )
    for p in ids:
        if p not in succ:
            log.append((t + 1, "consumed", ids[p], g[p], "at", p))
    g, ids = h, new
for l in log:
    print(*l)
print("in child at 151:", sorted((v, p, g[p]) for p, v in ids.items() if p[0] >= 11 and p[1] >= 0))

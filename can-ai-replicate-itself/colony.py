"""A colony grows for 1,500 steps."""

from loop import start, step

g = start()
miss = []


def ring(ox, oy):
    return [
        (ox + x, oy + y) for x in range(1, 9) for y in range(1, 9) if x in (1, 8) or y in (1, 8)
    ]


known = {}
for t in range(0, 1501):
    xs = [p[0] for p in g]
    ys = [p[1] for p in g]
    if t % 100 == 0 or t in (609,):
        print(
            t,
            "bbox",
            min(xs),
            max(xs),
            min(ys),
            max(ys),
            "size",
            max(xs) - min(xs) + 1,
            max(ys) - min(ys) + 1,
            "undefined so far",
            len(miss),
        )
    if t in (609, 760, 900, 1057, 1208, 1400):
        # rings at multiples of 11
        live = dead = 0
        for i in range(-12, 13):
            for j in range(-12, 13):
                R = ring(11 * i, -11 * j)
                walls = [(11 * i, -11 * j + y) for y in range(1, 9)]
                if all(g.get(w, 0) for w in walls) and all(
                    (q in g)
                    or any(
                        g.get((q[0] + a, q[1] + b), 0) >= 4
                        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    )
                    for q in R
                ):
                    sig = sum(g.get(q, 0) >= 4 for q in R)
                    if sig:
                        live += 1
                    else:
                        dead += 1
        print("  t", t, "closed rings live", live, "dead", dead)
    g = step(g, miss)

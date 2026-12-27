"""Harmless changes: how long can they be seen?"""

from loop import start, step

S = start()
for p, v in [((0, 1), 0), ((13, 7), 0), ((14, 8), 0), ((7, 4), 0), ((7, 3), 0), ((9, 3), 0)]:
    a = dict(S)
    b = dict(S)
    if v:
        b[p] = v
    else:
        b.pop(p)
    diff = []
    miss = []
    for t in range(0, 152):
        d = [(q, a.get(q, 0), b.get(q, 0)) for q in set(a) | set(b) if a.get(q, 0) != b.get(q, 0)]
        if d:
            diff.append((t, d))
        a = step(a)
        b = step(b, miss)
    print(p, v, "miss", len(miss), set(miss), "differs until", diff[-1][0])
    for t, d in diff[:12]:
        print("   ", t, d)

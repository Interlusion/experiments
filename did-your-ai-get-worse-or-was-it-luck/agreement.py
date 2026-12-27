# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Do the verdict and the interval of the figure ever contradict each other?"""

from rates import newc, np, stats

B = stats.binom
conf = 0
tot = 0
ex = []
for n in (10, 20, 30, 50, 75, 100, 150, 200):
    c = 0
    t = 0
    for s in range(1, 2 * n):
        p = s / 2 / n
        pm = B.pmf(np.arange(n + 1), n, p)
        f = np.convolve(pm, pm[::-1])
        for a in range(max(0, s - n), min(n, s) + 1):
            b = s - a
            if a <= b:
                continue
            P = 2 * f[n + a - b :].sum()
            lo, hi = newc(a, b, n)
            hi = round(hi * 100)
            t += 1
            if (P <= 0.05) != (hi < 0):
                c += 1
                ex.append((n, a, b, round(P, 3), hi))
    print(n, t, c)
print(
    ex[:5],
    max(e[3] for e in ex if e[4] < 0) if any(e[4] < 0 for e in ex) else None,
    max(e[4] for e in ex),
)
for r in (0.995, 0.99, 0.985, 0.98, 0.975, 0.97, 0.96, 0.95, 0.94, 0.93, 0.92, 0.9):
    print(r, "ISTQB", round(B.sf(588, 601, r), 4), "187/194", round(B.sf(186, 194, r), 4))

# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1"]
# ///
"""How many runs before and after it takes to notice a loss, and the exact power of the verdict."""

from math import ceil

from rates import cc, nform, np, power, rej

R50 = rej(50)
print("size n=50", max((power(R50, 50, p, p), p) for p in np.arange(0.5, 1, 0.005)))
for p2 in (0.84, 0.8, 0.78, 0.76, 0.75, 0.74, 0.73, 0.72, 0.71, 0.7):
    print("n50 power .94->", p2, round(power(R50, 50, 0.94, p2), 3))
for p2 in (0.89, 0.84, 0.79):
    n = nform(0.94, p2)
    print("need .94->", p2, n, "cc", cc(n, 0.94 - p2))
for p1, p2 in ((0.94, 0.84), (0.94, 0.74), (0.98, 0.94), (0.9, 0.8)):
    n = ceil(nform(p1, p2))
    if n < 450:
        R = rej(n)
        print(
            "check",
            p1,
            p2,
            n,
            "exact power",
            round(power(R, n, p1, p2), 3),
            "size",
            round(max(power(R, n, p, p) for p in np.arange(0.5, 1, 0.02)), 4),
        )
R100 = rej(100)
print("n100 .94->.84", power(R100, 100, 0.94, 0.84))
for n, p1, p2 in (
    (10, 0.9, 0.32),
    (20, 0.95, 0.62),
    (30, 0.93, 0.64),
    (50, 0.94, 0.73),
    (75, 0.95, 0.79),
    (100, 0.94, 0.80),
    (200, 0.94, 0.858),
    (152, 0.94, 0.84),
    (490, 0.94, 0.89),
):
    R = rej(n)
    print(
        n,
        p1,
        p2,
        round(power(R, n, p1, p2), 3),
        "size",
        round(max(power(R, n, p, p) for p in np.arange(0.5, 1, 0.02)), 4),
    )

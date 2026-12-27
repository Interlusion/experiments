# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "statsmodels==0.15.0"]
# ///
"""47 and 42 of 50: what several tests say, and how often the same system differs that much."""

from rates import newc, np, sk, stats, wil

print("47/42", wil(47, 50), wil(42, 50), "SK", sk(47, 42, 50), "newc", newc(47, 42, 50))
from statsmodels.stats.proportion import confint_proportions_2indep as c2

print("statsmodels newcomb", c2(42, 50, 47, 50, method="newcomb", compare="diff"))
for n in (50, 60, 70, 80, 90, 100, 150, 200):
    a, b = round(0.94 * n), round(0.84 * n)
    print(
        n,
        a,
        b,
        "SK",
        round(sk(a, b, n), 4),
        "Fisher",
        round(stats.fisher_exact([[a, n - a], [b, n - b]])[1], 4),
        "newc",
        [round(x, 3) for x in newc(a, b, n)],
    )
from statsmodels.stats.proportion import proportions_ztest

print("wilson 47/50", wil(47, 50), "42/50", wil(42, 50))
print("fisher two-sided", stats.fisher_exact([[47, 3], [42, 8]]))
print("one-sided", stats.fisher_exact([[47, 3], [42, 8]], alternative="greater"))
print("z pooled", proportions_ztest([47, 42], [50, 50]))
print(
    "barnard",
    stats.barnard_exact([[47, 3], [42, 8]]).pvalue,
    "boschloo",
    stats.boschloo_exact([[47, 3], [42, 8]]).pvalue,
)
# Same system differ by >=5
for n, d in ((50, 5), (50, 4), (50, 6), (50, 7), (50, 8)):
    for p in (0.8, 0.84, 0.89, 0.9, 0.94, 0.95, 0.98):
        pm = stats.binom.pmf(np.arange(n + 1), n, p)
        j = np.outer(pm, pm)
        a = np.abs(np.subtract.outer(np.arange(n + 1), np.arange(n + 1)))
        print(n, d, p, round(j[a >= d].sum(), 4), "drop only", round(j[a >= d].sum() / 2, 4))

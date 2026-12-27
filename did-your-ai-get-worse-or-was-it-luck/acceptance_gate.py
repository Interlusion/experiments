# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "statsmodels==0.15.0"]
# ///
"""The example of the ISTQB syllabus (601 cases, 589 must pass) and sampling plans with two rates."""

from scipy import stats

B = stats.binom
print("601: 1.96^2/4/.04^2", 1.959964**2 * 0.25 / 0.0016, ".98*601", 0.98 * 601)
print(
    "P(pass>=589) true .98",
    B.sf(588, 601, 0.98),
    "true .975",
    B.sf(588, 601, 0.975),
    ".97",
    B.sf(588, 601, 0.97),
    ".96",
    B.sf(588, 601, 0.96),
    ".94",
    B.sf(588, 601, 0.94),
    ".985",
    B.sf(588, 601, 0.985),
    ".99",
    B.sf(588, 601, 0.99),
)
# lower 95% one-sided Clopper-Pearson
print(
    "589/601 lower one-sided CP",
    stats.beta.ppf(0.05, 589, 13),
    "two-sided",
    stats.beta.ppf(0.025, 589, 13),
    stats.beta.ppf(0.975, 590, 12),
)
from statsmodels.stats.proportion import proportion_confint as pc

print("wilson 589/601", pc(589, 601, method="wilson"), "wald", pc(589, 601))
# min passes in 601 to show >=.98 with 95% conf
for k in range(585, 602):
    if B.sf(k - 1, 601, 0.98) <= 0.05:
        print("need", k, "of 601 to show 98")
        break
print(
    ".99^299",
    0.99**299,
    ".98^149",
    0.98**149,
    "wald moe at .98 n=170",
    1.96 * (0.98 * 0.02 / 170) ** 0.5,
)
# where does 170 come from?
for n in (47, 48, 150, 170, 171):
    print(n, pc(round(0.98 * n), n, method="wilson"), pc(round(0.98 * n), n, method="beta"))


# sampling plan: accept with prob>=1-a if p0, accept with prob<=b if p1
def plan(p0, p1, a, b):
    for n in range(5, 5000):
        c = B.ppf(b, n, p1)  # failures? do passes
        # smallest k with P(X>=k|p1)<=b
        k = int(B.isf(b, n, p1)) + 1
        while B.sf(k - 2, n, p1) <= b:
            k -= 1
        while B.sf(k - 1, n, p1) > b:
            k += 1
        if B.sf(k - 1, n, p0) >= 1 - a:
            return n, k, B.sf(k - 1, n, p0), B.sf(k - 1, n, p1)


for a, b in ((0.05, 0.05), (0.05, 0.1), (0.1, 0.1), (0.1, 0.05), (0.2, 0.05)):
    for p0, p1 in (
        (0.98, 0.94),
        (0.95, 0.9),
        (0.97, 0.94),
        (0.98, 0.95),
        (0.95, 0.85),
        (0.94, 0.84),
    ):
        print(p0, p1, "a", a, "b", b, plan(p0, p1, a, b))
print(
    "0 fails: upper 95% n=50,300,1000:", [1 - 0.05 ** (1 / n) for n in (50, 299, 300, 1000, 3000)]
)
print("50 of 50 wilson lower", pc(50, 50, method="wilson"))
# paired
for down, up in ((5, 0), (6, 0), (6, 1), (7, 2), (8, 1)):
    print(down, up, stats.binomtest(up, down + up, 0.5).pvalue)

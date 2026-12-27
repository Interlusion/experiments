"""Where does one euro more leave less? All incomes up to 300,000 euros, all gains up to 20,000."""

from law import kept, soft, splitting, tariff

T = [tariff(x) for x in range(0, 340_001)]
steps = {T[i + 1] - T[i] for i in range(len(T) - 1)}
print("tariff steps per euro:", steps)
# all incomes 0..300000, gains 0..20000: does kept() ever fall except 999->1000 ?
# above the limit kept(g+1)-kept(g)=1-(T[i+g+1]-T[i+g]) in {0,1}; below it is 1.
print("drops only at the edge:", steps <= {0, 1})
first = next(i for i in range(300_001) if T[i + 1000] - T[i] > 0 + 1)  # kept(1000)<999 means tax>1
print("lowest income where 1000 leaves less than 999:", first, T[first + 1000] - T[first])
for inc in (15000, 20_000, 30_000, 40_000, 50_000, 60_000, 80_000, 100_000, 300_000):
    tax = T[inc + 1000] - T[inc]
    be = next(g for g in range(1000, 5000) if kept(inc, g) >= 999)
    print(
        inc,
        "tax on 1000:",
        tax,
        "kept:",
        kept(inc, 1000),
        "even again at:",
        be,
        "tax there",
        T[inc + be] - T[inc],
        "| 1800 at once:",
        T[inc + 1800] - T[inc],
        "| 2577:",
        kept(inc, 2577),
    )
print("couple joint 80000, 1800 by one:", splitting(81800) - splitting(80000))
print(
    "soft: ", [(g, soft(40000, g)) for g in (999, 1000, 1001, 1100, 1500, 2000, 2500, 3000, 3500)]
)
# is soft monotone? and where does it meet the statute
bad = [
    (i, g) for i in range(0, 300001, 997) for g in range(990, 6000) if soft(i, g + 1) < soft(i, g)
]
print("soft drops:", len(bad), bad[:5])
print("rejoin", next(g for g in range(1001, 9000) if soft(40000, g) == kept(40000, g)))
worst = max(
    ((next(g for g in range(1000, 5000) if kept(i, g) >= 999)), i) for i in range(0, 300001, 500)
)
print("widest zone", worst)

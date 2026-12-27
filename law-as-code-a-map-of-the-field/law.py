"""§ 23 (3) sentence 5 and § 32a (1) EStG (tariff for 2026), whole euros, single filer.
Ignored: solidarity surcharge, church tax, losses, loss carry-overs, other § 23 gains."""

from math import floor

LIMIT = 1_000


def taxable(gain, limit=LIMIT):
    return 0 if gain < limit else gain


def tariff(x):
    x = floor(x)
    if x <= 12_348:
        return 0
    if x <= 17_799:
        y = (x - 12_348) / 10_000
        return floor(round((914.51 * y + 1_400) * y, 6))
    if x <= 69_878:
        z = (x - 17_799) / 10_000
        return floor(round((173.10 * z + 2_397) * z + 1_034.87, 6))
    if x <= 277_825:
        return floor(round(0.42 * x - 11_135.63, 6))
    return floor(round(0.45 * x - 19_470.38, 6))


def splitting(x):
    return 2 * tariff(x / 2)


def kept(income, gain, T=tariff):
    """What is left of the gain after the income tax it causes."""
    return gain - (T(income + taxable(gain)) - T(income))


def soft(income, gain):
    """§ 23 with the relief rule of § 19 (3) ErbStG: the tax may take at most half of what exceeds the limit."""
    tax = tariff(income + taxable(gain)) - tariff(income)
    return gain - min(tax, max(0, gain - LIMIT) / 2)

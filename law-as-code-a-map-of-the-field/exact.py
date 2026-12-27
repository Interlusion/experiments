"""The tariff in exact fractions, compared with law.py for every income up to 320,000 euros."""

from fractions import Fraction as F
from math import floor

from law import tariff


def t(x):
    if x <= 12348:
        return 0
    if x <= 17799:
        y = F(x - 12348, 10000)
        return floor((F("914.51") * y + 1400) * y)
    if x <= 69878:
        z = F(x - 17799, 10000)
        return floor((F("173.10") * z + 2397) * z + F("1034.87"))
    if x <= 277825:
        return floor(F("0.42") * x - F("11135.63"))
    return floor(F("0.45") * x - F("19470.38"))


print("differences:", sum(t(x) != tariff(x) for x in range(320001)))

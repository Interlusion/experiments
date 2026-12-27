"""How well can the numbers 0 to 99 be read off dials in the embedding of a language model?

A dial of period T puts the number n at the angle 2 pi n / T. For each model a ridge regression
learns the dials from 90 numbers and reads the other 10. Every fit is centred on its own 90 numbers.
Centring on all 100 leaks the held-out ones and gave results that were too low (GPT-2 on the dial of
100: 27 instead of 44 percent).
"""

import os
import pathlib
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # one core per process

import numpy as np
from fetch_numbers import DATA, MODELS

NUMBERS = np.arange(100)
ALL = [100, 10, 5, 2]
SETS = [[100], [10], [100, 10], [10, 5, 2], ALL, [100, 11, 7, 3]]


def targets(dials):
    """Cosine and sine per dial. On the dial of 2 the sine is always 0."""
    columns = []
    for period in dials:
        turn = 2 * np.pi * NUMBERS / period
        columns += [np.cos(turn)] + ([np.sin(turn)] if period != 2 else [])
    return np.stack(columns, 1)


def ridge(rows, wanted, train, test, strength):
    mean_x, mean_y = rows[train].mean(0), wanted[train].mean(0)
    x = rows[train] - mean_x
    weights = np.linalg.solve(x @ x.T + strength * np.eye(len(train)), wanted[train] - mean_y)
    return (rows[test] - mean_x) @ x.T @ weights + mean_y


def spread(rows):
    """Mean squared length of a row, the unit of the ridge term."""
    return ((rows - rows.mean(0)) ** 2).sum(1).mean()


def read(rows, dials, repeats=20, ridge_term=0.1, weighted=True):
    """Percent of held-out numbers read exactly right, and the mean miss."""
    rng = np.random.default_rng(0)
    wanted = targets(dials)
    strength = ridge_term * spread(rows)
    misses = []
    for _ in range(repeats):
        order = rng.permutation(100)
        for fold in range(10):
            test = order[fold::10]
            train = np.setdiff1d(NUMBERS, test)
            inner = np.array_split(rng.permutation(train), 6)
            precision = np.eye(wanted.shape[1])
            if weighted:
                # How far each dial can be trusted, measured inside the 90 numbers.
                rest = [
                    ridge(rows, wanted, np.setdiff1d(train, part), part, strength) - wanted[part]
                    for part in inner
                ]
                noise = np.cov(np.concatenate(rest).T).reshape(wanted.shape[1], -1)
                precision = np.linalg.pinv(noise + 1e-6 * np.eye(wanted.shape[1]))
            gap = ridge(rows, wanted, train, test, strength)[:, None, :] - wanted[None]
            nearest = np.einsum("ijk,kl,ijl->ij", gap, precision, gap).argmin(1)
            misses.append(np.abs(nearest - test))
    misses = np.concatenate(misses)
    return 100 * (misses == 0).mean(), misses.mean()


def within_an_hour_mark(rows, period):
    """Percent of held-out numbers whose angle is off by at most a twelfth of a turn."""
    rng = np.random.default_rng(0)
    wanted = targets([period])
    hits = []
    for _ in range(20):
        order = rng.permutation(100)
        for fold in range(10):
            test = order[fold::10]
            train = np.setdiff1d(NUMBERS, test)
            found = ridge(rows, wanted, train, test, 0.1 * spread(rows))
            off = np.arctan2(found[:, 1], found[:, 0]) - 2 * np.pi * test / period
            off = (off + np.pi) % (2 * np.pi) - np.pi
            hits.append(np.abs(off) / (2 * np.pi) <= 1 / 12)
    return 100 * np.concatenate(hits).mean()


def report(name):
    rows = np.load(DATA / f"{name}.npy").astype("f8")
    results = [read(rows, dials) for dials in SETS]
    shuffled = rows[np.random.default_rng(1).permutation(100)]
    return (
        [f"{exact:.1f}" for exact, _ in results]
        + [f"{read(shuffled, ALL, repeats=5)[0]:.1f}", f"{results[0][1]:.2f}"]
        + [f"{read(rows, ALL, weighted=False)[0]:.1f}"]
        + [
            " / ".join(f"{read(rows, dials, 5, term)[0]:.0f}" for term in (0.01, 1))
            for dials in ([100], ALL)
        ]
        + [" / ".join(f"{within_an_hour_mark(rows, period):.0f}" for period in (100, 10, 5))]
    )


if __name__ == "__main__":
    titles = [", ".join(map(str, dials)) for dials in SETS]
    titles += ["shuffled", "miss of 100", "unweighted", "100, ridge .01 / 1", "all, ridge .01 / 1"]
    titles += ["within 1/12 on 100 / 10 / 5"]
    lines = ["| model | " + " | ".join(titles) + " |", "|---" * (len(titles) + 1) + "|"]
    with ProcessPoolExecutor(4) as pool:
        for name, cells in zip(MODELS, pool.map(report, MODELS), strict=True):
            lines.append(f"| {name} | " + " | ".join(cells) + " |")
            print(lines[-1], flush=True)
    out = pathlib.Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    (out / "dials.md").write_text("\n".join(lines) + "\n")

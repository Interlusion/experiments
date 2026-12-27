"""Checks the saved networks: do they add, which dials did they choose, what does each do?"""

import math

import numpy as np
import torch
from model import load, spectrum, sums

P = 59
MAIN = "p59_f0.4_s0_wd1.0"
DIALS = (12, 22, 16)
x, y = sums(P)


def right(net, numbers=None):
    with torch.no_grad():
        return net(x, numbers).argmax(1) == y


def only(net, dials):
    """The number table reduced to its mean and the given dials."""
    n = np.arange(P)
    columns = [np.ones(P) / math.sqrt(P)]
    for turns in dials:
        angle = 2 * np.pi * turns * n / P
        columns += [np.cos(angle) * math.sqrt(2 / P), np.sin(angle) * math.sqrt(2 / P)]
    basis = np.stack(columns, 1)
    table = net.E.detach().numpy()[:P]
    return torch.tensor(basis @ (basis.T @ table), dtype=torch.float32)


def percent(hits):
    return round(100 * hits.float().mean().item(), 1)


def main_network():
    course, net, practised, unseen = load(MAIN)
    hits = right(net)
    print(sum(v.numel() for v in net.parameters()), "parameters")
    print(f"practised {hits[practised].sum()} of {len(practised)} right,", end=" ")
    print(f"unseen {hits[unseen].sum()} of {len(unseen)}")
    steps, log = list(course["steps"]), {int(row[0]): row for row in course["log"]}
    print("step | practised | unseen | share of the three dials")
    for step in (0, 100, 1000, 3000, 5000, 5500, 6000, 6500, 7000, 7200, steps[-1]):
        share = spectrum(course["E"][steps.index(step)][:P])[[d - 1 for d in DIALS]].sum()
        print(step, *(f"{100 * v:.1f}" for v in (*log[int(step)][1:3], share)), sep=" | ")
    share = spectrum(course["E"][-1][:P])
    print("dials:", {d: round(100 * float(share[d - 1]), 1) for d in DIALS})
    for dials in ([12], [22], [16], [12, 22], [12, 16], [22, 16], DIALS):
        print("only", *dials, "->", percent(right(net, only(net, dials))), "percent of all sums")


def small_networks():
    for seed in range(1, 6):
        course, net, _, unseen = load(f"small_p59_f0.4_s{seed}_wd1.0")
        first = int(course["log"][course["log"][:, 2] > 0.99][0, 0])
        share = spectrum(course["E"][-1][:P])
        dials = [int(k) + 1 for k in np.argsort(-share) if share[k] > 0.05]
        alone = [percent(right(net, only(net, [d]))) for d in dials]
        print(f"small, seed {seed}: over 99 percent at step {first},", end=" ")
        print(f"unseen {percent(right(net)[unseen])}, dials {sorted(dials)}, alone {alone}")


if __name__ == "__main__":
    main_network()
    small_networks()

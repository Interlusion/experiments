"""Trains a network on a + b modulo p and saves it with its number table every 100 steps.

usage: train.py [--seed 0] [--width 128] [--p 59] [--share 0.4] [--steps 40000]

Stops 4,000 steps after more than 99.9 percent of the unseen sums are right. Seed 0 with width 128
took just under eight minutes on two CPU threads.
"""

import argparse
import time

import numpy as np
import torch
import torch.nn.functional as F
from model import RUNS, Net, sums

parser = argparse.ArgumentParser()
parser.add_argument("--seed", type=int, default=0)
parser.add_argument("--width", type=int, default=128, help="64 for the small networks")
parser.add_argument("--p", type=int, default=59)
parser.add_argument("--share", type=float, default=0.4, help="share of the sums used for practice")
parser.add_argument("--steps", type=int, default=40000)
parser.add_argument("--out", default="new_", help="prefix of the saved files; keeps the old runs")
args = parser.parse_args()

torch.set_num_threads(2 if args.width == 128 else 1)
torch.manual_seed(args.seed)
net = Net(args.p, args.width)
x, y = sums(args.p)
order = torch.randperm(len(x))
practised, unseen = order[: int(args.share * len(x))], order[int(args.share * len(x)) :]
optimiser = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=1.0, betas=(0.9, 0.98))

log, tables, good, start = [], {}, 0, time.time()
for step in range(args.steps + 1):
    if step % 100 == 0:
        with torch.no_grad():
            answer = net(x)
        right = (answer.argmax(1) == y).float()
        log.append(
            (
                step,
                right[practised].mean().item(),
                right[unseen].mean().item(),
                F.cross_entropy(answer[practised], y[practised]).item(),
                F.cross_entropy(answer[unseen], y[unseen]).item(),
            )
        )
        tables[step] = net.E.detach().numpy().copy()
        if step % 1000 == 0:
            print(*(round(v, 4) for v in log[-1]), f"{time.time() - start:.0f} s", flush=True)
        good = good + 1 if log[-1][2] > 0.999 else 0
        if good >= 40:
            break
    loss = F.cross_entropy(net(x[practised]).double(), y[practised])
    optimiser.zero_grad()
    loss.backward()
    optimiser.step()

small = "" if args.width == 128 else "small_"
path = RUNS / f"{args.out}{small}p{args.p}_f{args.share}_s{args.seed}_wd1.0"
torch.save({"state": net.state_dict(), "tr": practised, "te": unseen}, f"{path}.pt")
np.savez_compressed(
    f"{path}.npz",
    log=np.array(log),
    steps=np.array(list(tables)),
    E=np.stack(list(tables.values())),
)
print("saved", path)

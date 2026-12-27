"""Writes out/clock-training.json, the data of the post's figure ClockTraining.

The website keeps them in src/data/figures/clock-training.ts. The finished network defines the
plane of each dial. Every snapshot is projected onto it, with number 0 at the top and one scale.
"""

import json
import pathlib

import numpy as np
from analyse import DIALS, MAIN, P
from model import load, spectrum

STEPS = [0, 100, 500, *range(1000, 5001, 1000), *range(5500, 8001, 500), 9000, 10000, 11700]

course, _, _, _ = load(MAIN)
tables = course["E"][:, :P]
snapshots = [list(course["steps"]).index(step) for step in STEPS]
log = {int(row[0]): row for row in course["log"]}
finished = tables[snapshots[-1]] - tables[snapshots[-1]].mean(0)
n = np.arange(P)


def percent(value):
    return round(100 * float(value))


def dial(turns):
    angle = 2 * np.pi * turns * n / P
    axes = np.stack([np.cos(angle) @ finished, np.sin(angle) @ finished], 1)
    plane, _ = np.linalg.qr(axes)
    plane *= np.sign((axes * plane).sum(0))
    flat = [(tables[i] - tables[i].mean(0)) @ plane for i in snapshots]
    radius = np.linalg.norm(flat[-1], axis=1).mean()
    start = np.angle(((flat[-1][:, 0] + 1j * flat[-1][:, 1]) * np.exp(-1j * angle)).sum())
    at = []
    for points in flat:
        turned = (points[:, 0] + 1j * points[:, 1]) * np.exp(-1j * start) / radius
        pairs = np.round(100 * np.stack([turned.imag, -turned.real], 1)).astype(int)
        at.append(" ".join(map(str, pairs.ravel())))
    step = pow(turns, -1, P)
    return {"turns": turns, "step": min(step, P - step), "at": at}


figure = {
    "STEPS": STEPS,
    "PRACTISED": [percent(log[step][1]) for step in STEPS],
    "UNSEEN": [percent(log[step][2]) for step in STEPS],
    "ON_DIALS": [percent(spectrum(tables[i])[[d - 1 for d in DIALS]].sum()) for i in snapshots],
    "CURVE": [
        [int(row[0]), percent(row[1]), percent(row[2])]
        for row in course["log"]
        if row[0] % 300 == 0 or row[0] == 100
    ],
    "DIALS": [dial(turns) for turns in DIALS],
}
out = pathlib.Path(__file__).parent / "out"
out.mkdir(exist_ok=True)
(out / "clock-training.json").write_text(json.dumps(figure))
print("wrote", out / "clock-training.json")

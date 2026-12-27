"""The network and the loading of saved runs, shared by the other scripts."""

import math
import pathlib

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

RUNS = pathlib.Path(__file__).parent / "runs"
HEADS = 4


class Net(nn.Module):
    """One-layer transformer without layer normalisation, after Nanda et al. 2023. Input "a b =".

    The names of the parameters are those in the saved files: E numbers, P positions, Q K V O
    attention, W and b the neurons, U the answer.
    """

    def __init__(self, p, width):
        super().__init__()
        self.p, neurons = p, 4 * width

        def normal(*shape, scale=width):
            return nn.Parameter(torch.randn(*shape) / math.sqrt(scale))

        self.E = normal(p + 1, width)
        self.P = normal(3, width)
        self.Q, self.K, self.V = (normal(HEADS, width // HEADS, width) for _ in range(3))
        self.O = normal(width, width)
        self.Wi = normal(neurons, width)
        self.bi = nn.Parameter(torch.zeros(neurons))
        self.Wo = normal(width, neurons)
        self.bo = nn.Parameter(torch.zeros(width))
        self.U = normal(width, p, scale=p)

    def forward(self, x, numbers=None):
        """`numbers` replaces the rows of the numbers 0 to p - 1, for the test with single dials."""
        table = self.E if numbers is None else torch.cat([numbers, self.E[self.p :]])
        h = table[x] + self.P
        q = torch.einsum("hkd,nd->nhk", self.Q, h[:, -1])
        k = torch.einsum("hkd,ntd->nhtk", self.K, h)
        v = torch.einsum("hkd,ntd->nhtk", self.V, h)
        a = (torch.einsum("nhk,nhtk->nht", q, k) / math.sqrt(q.shape[-1])).softmax(-1)
        r = h[:, -1] + torch.einsum("nht,nhtk->nhk", a, v).flatten(1) @ self.O.T
        r = r + F.relu(r @ self.Wi.T + self.bi) @ self.Wo.T + self.bo
        return r @ self.U


def sums(p):
    """All p * p questions "a b =" and their answers."""
    a, b = torch.meshgrid(torch.arange(p), torch.arange(p), indexing="ij")
    x = torch.stack([a.flatten(), b.flatten(), torch.full((p * p,), p)], 1)
    return x, (x[:, 0] + x[:, 1]) % p


def load(tag, p=59):
    """A saved run: the training log, the network, the practised and the unseen sums."""
    course = np.load(RUNS / f"{tag}.npz")
    saved = torch.load(RUNS / f"{tag}.pt", weights_only=True)
    net = Net(p, saved["state"]["E"].shape[1])
    net.load_state_dict(saved["state"])
    return course, net, saved["tr"], saved["te"]


def spectrum(table):
    """Share of the variance of a number table per frequency. Entry 0 is one turn per p numbers."""
    power = (np.abs(np.fft.rfft(table - table.mean(0), axis=0)) ** 2).sum(1)[1:]
    return power / power.sum()

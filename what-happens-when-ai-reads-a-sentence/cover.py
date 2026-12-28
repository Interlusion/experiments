# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers","numpy"]
# ///
"""Covers every combination of the words before "Bank"/"bank" and measures where the word ends up after the last step.

-1 is the average of the sentences about the one to sit on (English: the riverside), +1 the average of those about the one with the money.
"""
import itertools, json, re, sys, torch
from model import read, span, tokens
from sentences import WORD
SENTENCE = {"de": "Er zählte im Park sein Geld auf der Bank", "en": "She walked along the river with her money to the bank"}
AFTER = {"de": ["Auf der Bank im Park zählte er sein Geld", "Im Park auf der Bank zählte er sein Geld", "Auf der Bank", "Sein Geld zählte er auf der Bank", "Auf der Bank zählte er sein Geld"],
         "en": ["To the bank along the river she walked with her money", "Along the river to the bank she walked with her money", "To the bank", "With her money she walked to the bank", "To the bank she walked with her money"]}
lang = sys.argv[1]; w = WORD[lang]; G = json.load(open(f"bank_{lang}.json"))
H = [torch.stack([read(s)[0][0, :, span(s, w)[-1]] for s in g]) for g in G]
a, b = H[0].mean(0), H[1].mean(0); mid, d = (a + b) / 2, b - a
def score(h):
    """For states [..., step, numbers]."""
    return ((h - mid) * d).sum(-1) / (d * d).sum(-1).clamp_min(1e-9) * 2
A = torch.cat(H); y = torch.tensor([0] * len(H[0]) + [1] * len(H[1]))
for l in (0, 1, 5, 28):
    B = A[:, l] - A[:, l].mean(0); B = B / (B.norm(dim=1, keepdim=True) + 1e-9); Z = B @ B.T; Z.fill_diagonal_(-9)
    print(f"after {l} steps the nearest means the same in {int((y[Z.argmax(1)] == y).sum())} of {len(y)}")
z = [score(h)[:, 28] for h in H]; print("sentences after the last step:", [f"{x.min():.2f} to {x.max():.2f}" for x in z])
s = SENTENCE[lang]; off = tokens(s)[1]
W = [m for m in re.finditer(r"[^\W\d_]+", s)]; W = W[:[m.group() for m in W].index(w)]
T = [[t for t, (p, q) in enumerate(off) if p < m.end() and q > m.start()] for m in W]
covers = [tuple(t for i, on in enumerate(c) if on for t in T[i]) for c in itertools.product((0, 1), repeat=len(W))]
v = torch.cat([score(read(s, covers[i:i + 64])[0][:, :, span(s, w)[-1]])[:, 28] for i in range(0, len(covers), 64)])
names = [m.group() for m in W]; at = lambda *c: float(v[int("".join("1" if i in c else "0" for i in range(len(W))), 2)])
print(s, f"open {at():.2f}, all covered {at(*range(len(W))):.2f}"); [print(f"  without {n}: {at(i):.2f}") for i, n in enumerate(names)]
for t in AFTER[lang]: print(f"  {t}: {float(score(read(t)[0][0, :, span(t, w)[-1]])[28]):.2f}")
steps = score(read(s)[0][0, :, span(s, w)[-1]]); print("  open, by step:", [round(float(x), 2) for x in steps[1:]])
json.dump({"sentence": s, "words": names, "values": [round(float(x), 2) for x in v]}, open(f"cover_{lang}.json", "w"), ensure_ascii=False)

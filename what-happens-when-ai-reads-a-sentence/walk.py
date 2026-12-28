# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers","numpy"]
# ///
"""Follows one word through the 28 steps: averages the places of about 260 frequent words over ten sentences each and lists the nearest."""
import json, os, re, sys, torch
from collections import defaultdict
from model import model, tk
from sentences import lines
lang, word, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]); N = 10
MORE = {"de": ["Katze", "Pferd", "Kaninchen", "Vogel", "Maus"], "en": ["cat", "horse", "wolf", "rabbit", "bird", "bear"]}[lang]
W = json.load(open(f"../how-does-ai-know-that-dog-and-cat-are-related/map_{lang}.json"))["words"]
W = list(dict.fromkeys([w for w in W if len(tk(" " + w)["input_ids"]) == 1 and len(w) > 2][:260] + MORE)); want, got = set(W), defaultdict(list)
for s in lines(lang, seed):
    if len(s) > 80: continue
    for k in re.finditer(r"[^\W\d_]+", s):
        if k.group() in want and k.start() > 12 and len(got[k.group()]) < N: got[k.group()].append((s, k.end()))
use = [w for w in W if len(got[w]) >= 8]; J = sorted(((s, e, w) for w in use for s, e in got[w]), key=lambda j: len(j[0])); acc = {w: 0 for w in use}
with torch.no_grad():
    for a in range(0, len(J), 64):
        P = J[a:a + 64]; e = tk([p[0] for p in P], return_offsets_mapping=True, return_tensors="pt", padding=True); off = e.pop("offset_mapping").tolist()
        hs = model.model(**e, output_hidden_states=True).hidden_states
        for r, (s, end, w) in enumerate(P):
            t = max(j for j, (x, y) in enumerate(off[r]) if x < end <= y); acc[w] = acc[w] + torch.stack([h[r, t] for h in hs])
A = torch.stack([acc[w] / len(got[w]) for w in use]); out = []
for l in range(A.shape[1]):
    B = A[:, l] - A[:, l].mean(0); B = B / (B.norm(dim=1, keepdim=True) + 1e-9); z = B @ B[use.index(word)]; z[use.index(word)] = -9
    out.append([use[i] for i in z.topk(6).indices]); print(l, out[-1])
json.dump({"word": word, "words": len(use), "nearest": out}, open(f"walk_{lang}_{seed}.json", "w"), ensure_ascii=False, indent=1)

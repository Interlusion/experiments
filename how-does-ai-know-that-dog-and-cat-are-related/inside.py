# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers","numpy"]
# ///
"""Where a word lies inside a small open language model (Qwen3-0.6B), before and while it reads.

inside.py hund: averages the place of about 260 German words over ten sentences each and lists the nearest to Hund after every step.
inside.py bank: takes eighty sentences with "Bank" (forty benches, forty money banks) and asks after every step whether the nearest other "Bank" means the same.
"""
import json, os, random, re, sys
from collections import defaultdict
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
DATA, MODEL = os.environ.get("DATA", "data"), os.environ.get("MODEL", "Qwen/Qwen3-0.6B")
torch.set_num_threads(4); tk = AutoTokenizer.from_pretrained(MODEL); tk.padding_side = "right"
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval()
def sentences(seed):
    L = [l.rstrip("\n").split("\t", 2)[2] for l in open(f"{DATA}/deu_sentences.tsv", encoding="utf8")]
    random.seed(seed); random.shuffle(L); return L
@torch.no_grad()
def places(job):
    """For (sentence, end of the word): the state of the word's last token before the first and after every step."""
    out = [None] * len(job); order = sorted(range(len(job)), key=lambda i: len(job[i][0]))
    for a in range(0, len(order), 64):
        part = order[a:a + 64]; e = tk([job[i][0] for i in part], return_offsets_mapping=True, return_tensors="pt", padding=True); off = e.pop("offset_mapping").tolist()
        hs = model.model(**e, output_hidden_states=True).hidden_states
        for r, i in enumerate(part):
            t = max(j for j, (x, y) in enumerate(off[r]) if x < job[i][1] <= y); out[i] = np.stack([h[r, t].numpy() for h in hs])
    return np.stack(out)
def similar(B):
    B = B - B.mean(0); B = B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-9); return B @ B.T
def hund(seed):
    words = json.load(open("map_de.json"))["words"]; one = [w for w in words if len(tk(" " + w)["input_ids"]) == 1 and len(w) > 2][:260]
    want = set(one) | {"Katze", "Pferd", "Kaninchen", "Vogel", "Maus"}; got = defaultdict(list)
    for s in sentences(seed):
        if len(s) > 80: continue
        for k in re.finditer(r"[^\W\d_]+", s):
            if k.group() in want and len(got[k.group()]) < 10 and k.start() > 12: got[k.group()].append((s, k.end()))
    use = [w for w in got if len(got[w]) >= 8]; H = places([j for w in use for j in got[w]]); at = np.cumsum([0] + [len(got[w]) for w in use])
    A = np.stack([H[a:b].mean(0) for a, b in zip(at, at[1:])]); print(f"seed {seed}: {len(use)} words")
    for l in range(A.shape[1]):
        o = [use[j] for j in np.argsort(-similar(A[:, l])[use.index("Hund")]) if use[j] != "Hund"]
        print(f"  after {l} of {A.shape[1] - 1} steps: {', '.join(o[:6])}; Katze is number {o.index('Katze') + 1} of {len(o)}")
def bank():
    bench, money = r"\b(saß\w*|setz\w*|sitz\w*|Park|liegen|lag|schlief)\b", r"\b(Geld|Konto|überfallen|Kredit\w*|Räuber|Ersparnisse|Dollar|Euro|arbeitet\w*)\b"; G = [[], []]
    for s in sentences(5):
        k = re.search(r"\bBank\b", s)
        if not k or len(s) > 140: continue
        x, y = (bool(re.search(p, s[:k.start()])) for p in (bench, money))
        if x != y and not (re.search(bench, s) and re.search(money, s)): G[0 if x else 1].append((s, k.end()))
    S = [g[:40] for g in G]; json.dump([[s for s, _ in g] for g in S], open("bank_sentences.json", "w"), ensure_ascii=False, indent=1)
    H = places(S[0] + S[1]); y = np.r_[np.zeros(40), np.ones(40)]
    for l in range(H.shape[1]):
        spread = np.abs(H[:, l] - H[0, l]).max(); Z = similar(H[:, l]); np.fill_diagonal(Z, -9)
        print(f"  after {l} steps: " + ("all eighty at the same place" if spread == 0 else f"the nearest means the same in {int((y[Z.argmax(1)] == y).sum())} of 80"))
[hund(1), hund(2)] if sys.argv[1] == "hund" else bank()

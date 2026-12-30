"""A tiny language model that guesses letters: the Transformer of the big ones, only small. Also reads the sentences it learns from."""
import os, random, re, torch, torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
DATA = os.environ.get("DATA", "data"); FILE = {"de": "deu", "en": "eng"}
LETTERS = {"de": "\n abcdefghijklmnopqrstuvwxyzäöüßABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ0123456789.,!?:;'-„“",
           "en": "\n abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?:;'-\""}
SPAN = 96  # how many letters it can look back at
def sentences(lang, limit=700_000):
    """Sentences of 10 to 80 letters that use only LETTERS, shuffled. Returns (to learn from, kept back for the test)."""
    ok = re.compile("[" + re.escape(LETTERS[lang][1:]) + "]{10,80}")
    L = sorted({s for s in (l.rstrip("\n").split("\t", 2)[2].strip() for l in open(f"{DATA}/{FILE[lang]}_sentences.tsv", encoding="utf8")) if ok.fullmatch(s)})
    random.Random(1).shuffle(L); return L[2000:2000 + limit], L[:2000]
class Step(nn.Module):
    """One step: every letter looks back (attention), then does some calculating of its own."""
    def __init__(s, d, heads):
        super().__init__(); s.heads = heads; s.a, s.b = nn.LayerNorm(d), nn.LayerNorm(d)
        s.look, s.out = nn.Linear(d, 3 * d), nn.Linear(d, d); s.own = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))
    def forward(s, x):
        B, T, d = x.shape; q, k, v = (t.view(B, T, s.heads, -1).transpose(1, 2) for t in s.look(s.a(x)).chunk(3, -1))
        x = x + s.out(F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).reshape(B, T, d)); return x + s.own(s.b(x))
class Tiny(nn.Module):
    def __init__(s, lang, d=128, steps=4, heads=4):
        super().__init__(); s.letters = LETTERS[lang]; s.number = {c: i for i, c in enumerate(s.letters)}
        s.table, s.place = nn.Embedding(len(s.letters), d), nn.Embedding(SPAN, d); s.steps = nn.Sequential(*[Step(d, heads) for _ in range(steps)]); s.end = nn.LayerNorm(d)
        for p in s.parameters():
            if p.dim() > 1: nn.init.normal_(p, 0, 0.02)
    def forward(s, x): return s.end(s.steps(s.table(x) + s.place.weight[:x.shape[1]])) @ s.table.weight.T
    def encode(s, text): return torch.tensor([s.number[c] for c in text])
    @torch.no_grad()
    def chances(s, text):
        """The next letter after a text: {letter: chance}, best first."""
        p = s(s.encode("\n" + text)[None])[0, -1].softmax(-1); o = p.argsort(descending=True); return {s.letters[i]: float(p[i]) for i in o}
    @torch.no_grad()
    def write(s, n, seed, heat=0.8, most=80):
        """Writes n sentences letter by letter. heat < 1 prefers the likely letters."""
        g = torch.Generator().manual_seed(seed); x = torch.zeros(n, 1, dtype=torch.long)
        for _ in range(most): x = torch.cat([x, torch.multinomial((s(x[:, -SPAN:])[:, -1] / heat).softmax(-1), 1, generator=g)], 1)
        return ["".join(s.letters[i] for i in r[1:]).split("\n")[0] for r in x.tolist()]

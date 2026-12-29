# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","numpy"]
# ///
"""Finds three of the model's numbers that matter for two unfinished sentences, and measures the chance of the right letter for every setting of the three. Usage: dials.py de [after how many learning steps]"""
import itertools, json, math, sys, torch, torch.nn.functional as F
from tiny import Tiny
PAIR = {"de": [("Der Himmel ist bla", "u"), ("Die Katze schläf", "t")], "en": [("The water is col", "d"), ("I am hungr", "y")]}
NOTCH, REACH = 0.2, 4  # one notch of a dial, and how many there are to each side
lang = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 300; m = Tiny(lang); m.load_state_dict(torch.load(f"out/{lang}_{k}.pt"))
P = list(m.parameters()); names = [n for n, _ in m.named_parameters()]; X = [m.encode("\n" + c)[None] for c, _ in PAIR[lang]]; Y = [m.number[t] for _, t in PAIR[lang]]
def slopes(j):
    """Backpropagation: how the chance (as a logarithm) of right letter j changes with every single number."""
    m.zero_grad(); F.log_softmax(m(X[j])[0, -1], -1)[Y[j]].backward(); return [torch.zeros_like(p) if p.grad is None else p.grad.clone() for p in P]
@torch.no_grad()
def chances(turn):
    for (i, n), x in turn: P[i].view(-1)[n] += x * NOTCH
    r = [float(m(x)[0, -1].softmax(-1)[y]) for x, y in zip(X, Y)]
    for (i, n), x in turn: P[i].view(-1)[n] -= x * NOTCH
    return r
odds = lambda p: math.log(p / (1 - p)); back = lambda z: 1 / (1 + math.exp(-z))
A, B = slopes(0), slopes(1); found = set()
for f in (lambda a, b: a + b, lambda a, b: a - b, lambda a, b: a, lambda a, b: b, lambda a, b: torch.minimum(a.abs(), b.abs())):
    v = torch.cat([f(a, b).abs().flatten() * (0 if names[i].startswith(("table", "place")) else 1) for i, (a, b) in enumerate(zip(A, B))])
    ends = torch.tensor([p.numel() for p in P]).cumsum(0)
    for n in v.topk(14).indices.tolist(): i = int((ends <= n).sum()); found.add((i, n - (int(ends[i - 1]) if i else 0)))
S = [-4, -2, 0, 2, 4]; start = chances([]); one = {None: [[0, 0]] * 5} | {c: [[odds(p) - odds(q) for p, q in zip(chances([(c, x)]), start)] for x in S] for c in sorted(found)}
def guess(t):
    """The best both can reach with three dials, if their effects simply add up."""
    return max(min(back(odds(start[j]) + sum(one[c][x][j] for c, x in zip(t, xs))) for j in (0, 1)) for xs in itertools.product(range(5), repeat=3))
torn = [c for c in one if c and max(-r[0] * r[1] for r in one[c]) > 0.3]  # helps one sentence, harms the other
strong = [c for c in sorted(found, key=lambda c: -max(min(r) + 0.3 * max(r) for r in one[c])) if c not in torn][:36]
def judge(t):
    """How far both can get, if the goal (over half for both) needs all three dials and the third has to stop halfway."""
    g = {xs: chances(list(zip(t, xs))) for xs in itertools.product(S, repeat=3)}; top = max(g, key=lambda x: min(g[x])); without = {x: c for x, c in g.items() if x[2] == 0}
    lost = max(without[top[0], top[1], 0][j] - g[top][j] for j in (0, 1))
    if max(min(c) for c in without.values()) > 0.5 or abs(top[2]) in (0, 4) or lost < 0.03: return 0
    return min(g[top])
pairs = [p for p in itertools.combinations(strong, 2) if guess((*p, None)) < 0.52]  # not enough without the third dial
best = max(sorted(((*p, c) for p in pairs for c in torn), key=guess, reverse=True)[:60], key=judge); print("both reach", round(judge(best), 2))
R = range(-REACH, REACH + 1); grid = [[round(p * 100) for p in chances(list(zip(best, xs)))] for xs in itertools.product(R, repeat=3)]
at = {xs: g for xs, g in zip(itertools.product(R, repeat=3), grid)}; top = max(at, key=lambda x: min(at[x]))
score = lambda x: sum(math.log(max(p, 0.5)) for p in at[x]); here = (0, 0, 0); way = [here]
while True:
    near = [n for d in range(3) for s in (-1, 1) if (n := tuple(v + s * (e == d) for e, v in enumerate(here))) in at]; n = max(near, key=score)
    if score(n) <= score(here): break
    here = n; way.append(here)
print(lang, "numbers:", [(names[i], n) for i, n in best], "start", at[0, 0, 0], "best", top, at[top], "following the slope", len(way) - 1, "notches to", here, at[here])
for d in range(3): print("  dial", "ABC"[d], {x: at[tuple(x * (e == d) for e in range(3))] for x in R})
json.dump({"after": k, "sentences": PAIR[lang], "numbers": [f"{names[i]}[{n}]" for i, n in best], "notch": NOTCH, "chances": grid}, open(f"dials_{lang}.json", "w"), ensure_ascii=False)

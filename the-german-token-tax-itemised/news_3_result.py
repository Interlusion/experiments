# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken==0.14.0", "tokenizers==0.23.3", "sentencepiece==0.2.3"]
# ///
"""Final news corpus: WMT news test sets 2014-2021 (2022 was no longer news only, so it is out)."""

import json
import math

from tokenizers_used import load

w1, w2 = json.load(open("wmt.json")), json.load(open("wmt2.json"))
N = {"en": 2037, "de": 1984}
c = {k: (w1[k][0] + w2[k][0][: -N[k]], w1[k][1] + w2[k][1][: -N[k]]) for k in N}
json.dump(c, open("wmt_final.json", "w"), ensure_ascii=False)
print({k: len(v[0]) for k, v in c.items()}, sum(len(v[0]) for v in c.values()))
T = load()
f = {
    "chars": len,
    "words": lambda x: len(x.split()),
    **{n: (lambda x, t=t: len(t.ids(x))) for n, t in T.items()},
}
for n, g in f.items():
    a, b = (g("\n".join(c[k][1])) / g("\n".join(c[k][0])) for k in ("en", "de"))
    L = math.sqrt(a * b)
    if n == "chars":
        LC = L
    print(
        f"{n:22} EN-born {a:.3f}  DE-born {b:.3f}  middle {L:.3f}  padding {math.sqrt(a / b):.3f}  tokenizer {L / LC:.3f}"
    )

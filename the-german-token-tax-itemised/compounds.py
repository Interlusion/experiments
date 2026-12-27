# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken==0.14.0", "tokenizers==0.23.3", "sentencepiece==0.2.3", "compound-split==1.0.2"]
# ///
"""Write compounds apart. A split counts only if both halves are words of their own in German news (WMT) or here."""

import collections
import json
import random
import re

from compound_split import char_split
from tokenizers_used import load

P = json.load(open("corpus.json"))
T = load(
    [
        "GPT-4 (cl100k)",
        "GPT-4o…5 (o200k)",
        "Llama 4",
        "Mistral Large 4",
        "Gemma 4",
        "Qwen4",
        "DeepSeek V4.1",
        "Teuken 7B",
    ]
)
DE = "\n\n".join("\n\n".join(p["de"]) for p in P)
EN = "\n\n".join("\n\n".join(p["en"]) for p in P)
w1, w2 = json.load(open("wmt.json")), json.load(open("wmt2.json"))
V = collections.Counter(
    re.findall(
        r"[A-Za-zÄÖÜäöüß]+",
        " ".join(w1["en"][1] + w1["de"][1] + w2["en"][1] + w2["de"][1]) + " " + DE,
    )
)


def ok(a):
    c = (
        [a]
        + ([a[:-1]] if a.endswith("s") else [])
        + ([a[:-1], a[:-2]] if a.endswith("en") else [])
        + [a + "e", a + "en", a + "n"]
    )
    return any(V[x.capitalize()] >= 4 or V[x.lower()] >= 8 for x in c if len(x) > 3)


def parts(w):
    if len(w) < 9:
        return [w]
    for s, a, b in char_split.split_compound(w)[:3]:
        if len(a) > 3 and len(b) > 3 and V[b.capitalize()] >= 3 and ok(a):
            return parts(a) + parts(b) if len(a) > 10 else [a] + parts(b)
    return [w]


seen = collections.Counter()
sp = {}


def rep(j):
    def f(m):
        p = parts(m[0])
        if len(p) < 2:
            return m[0]
        sp[m[0]] = p
        seen[m[0]] += 1
        return j.join(p)

    return f


NOUN = re.compile(r"(?<![A-Za-zÄÖÜäöüß])[A-ZÄÖÜ][a-zäöüß]{8,}(?![A-Za-zÄÖÜäöüß])")
S = NOUN.sub(rep(" "), DE)
k = sum(seen.values())
H = NOUN.sub(rep("-"), DE)
nw = len(re.findall(r"\S+", DE))
print("split", k, "of", nw, "words, distinct", len(sp))
random.seed(4)
print(["|".join(sp[w]) for w in random.sample(sorted(sp), 70)])
glue = lambda t: re.sub(r"(?<=\w) (?=\w)", "", t)
for n, t in T.items():
    b = len(t.ids(DE))
    e = len(t.ids(EN))
    print(
        f"{n:20} space {len(t.ids(S)) / b - 1:+.4f} hyphen {len(t.ids(H)) / b - 1:+.4f} no spaces DE {len(t.ids(glue(DE))) / b - 1:+.3f} EN {len(t.ids(glue(EN))) / e - 1:+.3f}"
    )
print("chars", len(glue(DE)) / len(DE) - 1, len(glue(EN)) / len(EN) - 1)
# what one compound costs vs. its parts, o200k, mid-sentence
t = T["GPT-4o…5 (o200k)"]
tok = lambda w: len(t.ids("x " + w)) - 1
a = sum(tok(w) * c for w, c in collections.Counter({w: seen[w] // 2 for w in sp}).items())
b = sum(tok(" ".join(sp[w])) * (seen[w] // 2) for w in sp)
n = sum(seen[w] // 2 for w in sp)
print(
    "per compound",
    a / n,
    "apart",
    b / n,
    "cheaper/same/dearer apart",
    [
        sum(
            (seen[w] // 2)
            for w in sp
            if (tok(" ".join(sp[w])) - tok(w) > 0) - (tok(" ".join(sp[w])) - tok(w) < 0) == s
        )
        for s in (-1, 0, 1)
    ],
)

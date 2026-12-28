# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy","scipy","scikit-learn"]
# ///
"""Gives the counting program a word it has never seen, in four sentences, and asks for the nearest words on the map.

The words of the four sentences are left out of the answer: the new word's place is worked out from theirs, so they are near it in any case.
"""
import json, sys
import numpy as np
from count import WINDOW, load, split, surprise
from words import words
TEXT = {"en": ["A bottle of tezgüino is on the table.", "Everyone likes tezgüino.", "Tezgüino makes you drunk.", "We make tezgüino out of corn."],
        "de": ["Eine Flasche Tezgüino steht auf dem Tisch.", "Jeder mag Tezgüino.", "Tezgüino macht betrunken.", "Wir machen Tezgüino aus Mais."]}
CLUES = {"en": ["bottle", "table", "likes", "drunk", "corn"], "de": ["flasche", "tisch", "mag", "betrunken", "mais"]}  # picked by hand
lang = sys.argv[1]; vocab, n, table, z = load(lang); ix = {w: i for i, w in enumerate(vocab)}; shown = words(lang)[0]
P, c = surprise(table); own = {w for s in TEXT[lang] for w in split(s)}
def place(sents, without=()):
    k = np.zeros(len(vocab))
    for s in map(split, sents):
        for i in (i for i, w in enumerate(s) if w == "tezgüino"):
            for j in range(max(0, i - WINDOW), min(len(s), i + WINDOW + 1)):
                if j != i and s[j] in ix and s[j] not in without: k[ix[s[j]]] += 1
    row = np.where(k > 0, np.maximum(np.log(np.maximum(k, 1e-9) / (k.sum() * c)), 0), 0)
    x = z["Vt"] @ row / np.sqrt(z["s"]); return x / np.linalg.norm(x)
def nearest(sents, without=(), top=8):
    y = z["X"] @ place(sents, without); return [shown[w] for w in sorted(shown.keys() - own, key=lambda w: -y[ix[w]])[:top]]
def beside(clue, top=6, least=3):
    """Words of the map that stand near the clue more often than chance would have it, most surprising first."""
    t, r = table[ix[clue]].toarray().ravel(), P[ix[clue]].toarray().ravel()
    return [[shown[w], int(t[ix[w]])] for w in sorted((w for w in shown if t[ix[w]] >= least and r[ix[w]] > 0), key=lambda w: -r[ix[w]])[:top]]
out = {"clues": [{"word": w, "count": n[w], "beside": beside(w)} for w in CLUES[lang]],
       "after": [nearest(TEXT[lang][:i]) for i in range(1, 5)],
       "without": {w: nearest(TEXT[lang], {w}) for w in CLUES[lang]}}
for k in out["clues"]: print(k["word"], k["count"], k["beside"])
for i, a in enumerate(out["after"], 1): print(i, a)
for w, a in out["without"].items(): print("without", w, a)
print("counts", {w: n.get(w) for w in sorted(own)})
json.dump(out, open(f"unknown_{lang}.json", "w"), ensure_ascii=False, indent=1)

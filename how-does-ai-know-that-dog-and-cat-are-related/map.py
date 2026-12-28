# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy","scipy","scikit-learn","umap-learn"]
# ///
"""Draws the map: about 1,100 everyday words, laid out flat with UMAP, each with its eight nearest words."""
import json, sys, warnings
import numpy as np, umap
from count import load
from regions import place
from words import words
warnings.filterwarnings("ignore")
lang = sys.argv[1]; vocab, n, _, z = load(lang); ix = {w: i for i, w in enumerate(vocab)}
shown = words(lang)[0]; ws = sorted(shown, key=lambda w: -n[w]); A = z["X"][[ix[w] for w in ws]]
Z = A @ A.T; np.fill_diagonal(Z, -1); near = np.argsort(-Z, axis=1)[:, :8]
Y = umap.UMAP(n_neighbors=12, min_dist=0.7, metric="cosine", random_state=7).fit_transform(A)
Y -= Y.min(0); Y /= Y.max(0); Y[:, 1] = 1 - Y[:, 1]
X, Y = (Y * 1000).round().astype(int).T; names = [shown[w] for w in ws]
json.dump({"words": names, "x": X.tolist(), "y": Y.tolist(), "near": near.tolist(), "regions": place(lang, names, X, Y)}, open(f"map_{lang}.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(lang, len(ws), "words")

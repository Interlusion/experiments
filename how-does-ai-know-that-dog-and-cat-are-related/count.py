# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy","scipy","scikit-learn"]
# ///
"""Counts which words stand close together and turns every word's row of counts into a place.

Nothing else goes in: no dictionary, no grammar, no list of animals.
"""
import os, re, sys, time
from collections import Counter
import numpy as np, scipy.sparse as sp
from sklearn.utils.extmath import randomized_svd

DATA = os.environ.get("DATA", "data")
FILES = {"en": "eng_sentences.tsv", "de": "deu_sentences.tsv"}
WINDOW, SMALLEST, SIZE = 5, 20, 200
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?")

def split(text): return WORD.findall(text.lower())

def load(lang):
    """Vocabulary with counts, the table of neighbours, and the places."""
    v = [l.rstrip("\n").split("\t") for l in open(f"{DATA}/vocab_{lang}.txt", encoding="utf8")]
    z = np.load(f"{DATA}/counts_{lang}.npz")
    table = sp.csr_matrix((z["data"], z["indices"], z["indptr"]), shape=(len(v),) * 2)
    return [w for w, _ in v], {w: int(n) for w, n in v}, table, np.load(f"{DATA}/places_{lang}.npz")

def surprise(table):
    """How much more often two words meet than chance would have it (positive PMI, contexts to the power 0.75)."""
    r = np.asarray(table.sum(1)).ravel(); c = r ** 0.75; c /= c.sum(); t = table.tocoo()
    v = np.log(t.data / (r[t.row] * c[t.col])); k = v > 0
    return sp.coo_matrix((v[k], (t.row[k], t.col[k])), shape=table.shape).tocsr(), c

def main(lang):
    t0 = time.time()
    sents = [split(l.rstrip("\n").split("\t", 2)[2]) for l in open(f"{DATA}/{FILES[lang]}", encoding="utf8")]
    count = Counter(w for s in sents for w in s)
    vocab = [w for w, n in count.most_common() if n >= SMALLEST]; ix = {w: i for i, w in enumerate(vocab)}
    flat = np.concatenate([np.array([ix.get(w, -1) for w in s] + [-2], dtype=np.int32) for s in sents]); sent = np.cumsum(flat == -2)
    table = sp.csr_matrix((len(vocab),) * 2, dtype=np.float32)
    for d in range(1, WINDOW + 1):
        a, b = flat[:-d], flat[d:]; ok = (a >= 0) & (b >= 0) & (sent[:-d] == sent[d:])
        table = table + sp.coo_matrix((np.ones(ok.sum(), np.float32), (a[ok], b[ok])), shape=table.shape).tocsr()
    table = (table + table.T).tocsr()
    P, _ = surprise(table); U, s, Vt = randomized_svd(P, SIZE, n_iter=7, random_state=0)
    X = U * np.sqrt(s); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9
    np.savez(f"{DATA}/counts_{lang}.npz", data=table.data, indices=table.indices, indptr=table.indptr)
    np.savez(f"{DATA}/places_{lang}.npz", X=X.astype(np.float32), s=s, Vt=Vt.astype(np.float32))
    open(f"{DATA}/vocab_{lang}.txt", "w", encoding="utf8").write("\n".join(f"{w}\t{count[w]}" for w in vocab))
    print(f"{lang}: {len(sents):,} sentences, {sum(count.values()):,} words, {len(vocab):,} of them different and used at least {SMALLEST} times, {time.time()-t0:.0f} seconds")
    for q in {"en": ["dog", "cookie", "hot", "piano", "monday", "strawberry"], "de": ["hund", "cookie", "heiß", "klavier", "montag", "geige"]}[lang]:
        z = X @ X[ix[q]]; print(f"  {q} ({count[q]}):", ", ".join(f"{vocab[i]} {z[i]:.2f}" for i in np.argsort(-z)[1:9]))
    for a, b in {"en": [("dog", "cat"), ("dog", "car"), ("hot", "cold")], "de": [("hund", "katze"), ("hund", "auto"), ("heiß", "kalt"), ("klavier", "tennis")]}[lang]:
        z = X @ X[ix[a]]; print(f"  {a}/{b}: {z[ix[b]]:.2f}, number {int((z > z[ix[b]]).sum())}")

if __name__ == "__main__": main(sys.argv[1])

# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken==0.14.0", "tokenizers==0.23.3", "sentencepiece==0.2.3"]
# ///
import json
import re
import statistics as st

from tokenizers_used import load, vocab

P = json.load(open("corpus.json"))
T = load()
J = lambda b: "\n\n".join(b)
W = lambda t: len(re.findall(r"\S+", t))
en = [J(p["en"]) for p in P]
de = [J(p["de"]) for p in P]
ce, cd = sum(map(len, en)), sum(map(len, de))
we, wd = sum(map(W, en)), sum(map(W, de))
print("chars", ce, cd, cd / ce, "words", we, wd, wd / we)
print(
    f"{'tok':22} {'vocab':>7} {'en':>7} {'de':>7} total  median min max  tpw_en tpw_de cpt_en cpt_de"
)
R = {}
IDS = [p["id"] for p in P]
for n, t in T.items():
    a = [len(t.ids(x)) for x in en]
    b = [len(t.ids(x)) for x in de]
    r = [y / x for x, y in zip(a, b)]
    R[n] = dict(vocab=vocab(t), en=dict(zip(IDS, a)), de=dict(zip(IDS, b)))
    print(
        f"{n:22} {vocab(t):7} {sum(a):7} {sum(b):7} {sum(b) / sum(a):.3f} {st.median(r):.3f} {min(r):.3f} {max(r):.3f}  {sum(a) / we:.3f} {sum(b) / wd:.3f} {ce / sum(a):.2f} {cd / sum(b):.2f}"
    )
json.dump(R, open("counts.json", "w"), ensure_ascii=False, indent=1)
o = R["GPT-4o…5 (o200k)"]
rr = sorted(
    (b / a, len(x) and len(y) / len(x), W(y) / W(x), p["author"][:7], p["id"])
    for a, b, x, y, p in zip(o["en"].values(), o["de"].values(), en, de, P)
)
for r in rr:
    print("%.3f chars %.3f words %.3f %s %s" % r)

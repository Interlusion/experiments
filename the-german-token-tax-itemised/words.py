# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken==0.14.0", "tokenizers==0.23.3", "sentencepiece==0.2.3"]
# ///
import collections
import json
import re

from tokenizers_used import SP, load

P = json.load(open("corpus.json"))
T = load(["GPT-4 (cl100k)", "GPT-4o…5 (o200k)", "Mistral Large 4", "Teuken 7B", "LLäMmlein"])
WR = re.compile(r"[A-Za-zÄÖÜäöüß]+")


def words(l):
    return [w for p in P for w in WR.findall("\n".join(p[l]))]


en, de = words("en"), words("de")


def cnt(t, w):  # tokens of the word with a leading space
    if isinstance(t, SP):
        return len(t.ids(w))
    a = len(t.ids("x " + w)) - len(t.ids("x"))
    return a


for n, t in T.items():
    print("==", n)
    c = {w: cnt(t, w) for w in set(en) | set(de)}
    for l, ws in (("en", en), ("de", de)):
        N = len(ws)
        tot = sum(c[w] for w in ws)
        extra = tot - N
        one = sum(c[w] == 1 for w in ws) / N
        b = collections.OrderedDict()
        for lo, hi in ((1, 6), (7, 11), (12, 99)):
            s = [w for w in ws if lo <= len(w) <= hi]
            b[f"{lo}-{hi}"] = (
                round(len(s) / N, 3),
                round(sum(c[w] for w in s) / len(s), 2),
                round(sum(c[w] - 1 for w in s) / extra, 3),
            )
        print(
            l,
            "words",
            N,
            "word tokens",
            tot,
            "extra",
            extra,
            "one-token words %.3f" % one,
            "len %.2f" % (sum(map(len, ws)) / N),
            dict(b),
        )
    if "o200k" in n:
        top = collections.Counter()
        for w in de:
            top[w] += c[w] - 1
        print(top.most_common(40))
        top = collections.Counter()
        for w in en:
            top[w] += c[w] - 1
        print(top.most_common(25))

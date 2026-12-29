# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","numpy"]
# ///
"""What the trained model does with a few beginnings, how much of its writing is copied, and how long trying out every number would take. Usage: measure.py de"""
import json, re, sys, time, torch, torch.nn.functional as F
from tiny import SPAN, Tiny, sentences
lang = sys.argv[1]; T = json.load(open(f"train_{lang}.json")); last = T["stages"][-1]["steps"]
learn, test = sentences(lang); known = set(learn); words = {w for s in learn for w in re.findall(r"[^\W\d_]+", s)}; m = Tiny(lang); out = {}
QUOTED = {"Warst du wirklich ein großer Kaiser?", "Das ist die grüne Lehrerin.", "Wir haben uns verkauft.", "I know you know nothing about what you must do.", "Tom is really wearing the teacher.", "Mary is a translating mistake."}
def load(k): m.load_state_dict(torch.load(f"out/{lang}_{k}.pt")); return m
def rest(start, n, seed=3, heat=0.8):
    g = torch.Generator().manual_seed(seed); x = m.encode("\n" + start)[None].repeat(n, 1)
    with torch.no_grad():
        for _ in range(70): x = torch.cat([x, torch.multinomial((m(x[:, -SPAN:])[:, -1] / heat).softmax(-1), 1, generator=g)], 1)
    return ["".join(m.letters[i] for i in r[1:]).split("\n")[0] for r in x.tolist()]
out["share of sentences with Tom"] = round(100 * sum(bool(re.search(r"\bToms?\b", s)) for s in learn) / len(learn), 1)
for k in (100, 1000, last):
    load(k); W = [w for s in range(4) for w in m.write(250, 100 + s) if len(w) >= 10]; real = [w in words for s in W for w in re.findall(r"[^\W\d_]+", s)]
    out[f"after {k}"] = {"sentences": len(W), "copied word for word": round(100 * sum(w in known for w in W) / len(W), 1), "words that exist": round(100 * sum(real) / len(real), 1), "with Tom": round(100 * sum(bool(re.search(r"\bToms?\b", w)) for w in W) / len(W), 1)}
load(last)
S = {"de": ["Die Hauptstadt von Frankreich ist ", "Der Himmel ist ", "Tom hat ", "Ich liebe ", "Der Sinn des Lebens ist "], "en": ["The capital of France is ", "The sky is ", "Tom has ", "I love ", "The meaning of life is "]}[lang]
out["beginnings"] = {s: rest(s, 8) for s in S}
E = [w[len(S[0]):] for w in rest(S[0], 200, 5)]; out["Paris among 200 endings"] = sum("Paris" in w for w in E); out["the first 50 of them"] = E[:50]
out["the answer was among the sentences"] = {"de": "Die Hauptstadt von Frankreich ist Paris.", "en": "The capital of France is Paris."}[lang] in known
W = [w for s in range(2) for w in m.write(250, 100 + s)]; out["quoted in the post"] = [w for w in W if w not in known and w in QUOTED]
b = torch.randint(0, len(m.letters), (64, SPAN + 1)); t = []
for _ in range(6): a = time.time(); F.cross_entropy(m(b[:, :-1]).flatten(0, 1), b[:, 1:].flatten()).backward(); t.append(time.time() - a)
u = []
with torch.no_grad():
    for _ in range(6): a = time.time(); m(b[:, :-1]); u.append(time.time() - a)
out["seconds"] = {"one step with backpropagation": round(min(t), 3), "one guess at the same letters": round(min(u), 3), "hours to try every number once": round(min(u) * T["numbers"] / 3600, 1)}
print(json.dumps(out, ensure_ascii=False, indent=1)); json.dump(out, open(f"measure_{lang}.json", "w"), ensure_ascii=False, indent=1)

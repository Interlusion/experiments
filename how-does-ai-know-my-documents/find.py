# /// script
# requires-python = ">=3.12"
# dependencies = ["torch", "transformers", "snowballstemmer"]
# ///
"""Looks for the rule that answers each question, twice: by meaning (a place on a map for every rule and every question, nearest first) and by shared words (BM25 on word stems, the usual formula of search engines).
Usage: find.py de|en"""
import collections, json, math, re, sys, time, torch, torch.nn.functional as F, snowballstemmer
from transformers import AutoModel, AutoTokenizer
from rules import RULES, passages
torch.set_num_threads(6); lang = sys.argv[1]; NAME = "Qwen/Qwen3-Embedding-0.6B"; ASK = json.load(open("questions.json")); DOC = passages(lang)
TASK = "Given a question from a tenant, retrieve the paragraph of the house rules that answers it"
tk = AutoTokenizer.from_pretrained(NAME, padding_side="left"); m = AutoModel.from_pretrained(NAME, dtype=torch.float32).eval()
@torch.no_grad()
def place(texts):
    x = tk(texts, padding=True, return_tensors="pt"); return F.normalize(m(**x).last_hidden_state[:, -1], dim=-1)
t = time.time(); d = place(DOC); t1 = time.time(); q = place([f"Instruct: {TASK}\nQuery:{a[lang]}" for a in ASK]); near = (q @ d.T).tolist(); t2 = time.time()
stem = snowballstemmer.stemmer({"de": "german", "en": "english"}[lang]).stemWord
STOP = {stem(w) for w in {"de": "ab aber als am an auch auf aus bei beim bin bis da damit das dass dein dem den denn der des die dies dir doch du ein eine einem einen einer es für geht gern habe hab hat hätte ich ihm ihn ihr im in ist ja jemand jemanden kann kein keine man mein meine meinem meinen meiner mich mir mit muss nach nicht noch nur ob oder okay schon sein sich sie sind so soll um und uns vom von vor wann war was wem wen wenn wer wie wird wo wohin zu zum zur darf dürfen eigentlich".split(), "en": "a about actually am an and any are as at be been by can could do does for from get have he how i i'd i'm i've if in into is it its it's me my of off okay on or our out s she should so someone that the their them there they this to too up was we what when where which while who will with would you your".split()}[lang]}
words = lambda s: [w for w in map(stem, re.findall(r"[\w']+", s.lower())) if w not in STOP]
docs = [collections.Counter(words(p)) for p in DOC]; mean = sum(c.total() for c in docs) / len(docs); has = collections.Counter(w for c in docs for w in c)
def bm25(question, c, k=1.2, b=.75): return sum(math.log(1 + (len(docs) - has[w] + .5) / (has[w] + .5)) * c[w] * (k + 1) / (c[w] + k * (1 - b + b * c.total() / mean)) for w in set(words(question)) if c[w])
order = lambda s: sorted(range(len(DOC)), key=lambda i: -s[i])
out = []
for a, s in zip(ASK, near):
    w = [bm25(a[lang], c) for c in docs]; o = order(s); by_words = [i + 1 for i in order(w) if w[i] > 0]
    out.append({"question": a[lang], "answered by": a["answered by"], "near": a["near"], "added": a.get("added", False), "order": [i + 1 for i in o], "nearness": [round(s[i], 3) for i in range(len(DOC))], "by words": by_words})
    r = a["answered by"]; print(f"{'§%2d' % r if r else '  – '} {a[lang][:66]:66} map {'place %2d' % (out[-1]['order'].index(r) + 1) if r else '        '} {[i + 1 for i in o[:3]]} {s[o[0]]:.2f} {s[o[2]]:.2f} | words {by_words[:3]}")
blind = [x for x in out if not x["added"]]; known = [x for x in blind if x["answered by"]]; place_of = lambda x, l: x[l].index(x["answered by"]) + 1 if x["answered by"] in x[l] else 99
for l in ("order", "by words"): print(l, f"first {sum(place_of(x, l) == 1 for x in known)}, among the first three {sum(place_of(x, l) <= 3 for x in known)} of {len(known)}")
best = lambda c: [max(x["nearness"]) for x in blind if c(x)]
for n, c in (("answered", lambda x: x["answered by"]), ("near", lambda x: x["near"]), ("nothing", lambda x: not x["answered by"] and not x["near"])): b = best(c); print(f"nearness of the best rule, {n}: {min(b):.2f} to {max(b):.2f}, mean {sum(b) / len(b):.2f} ({len(b)})")
print(f"rules {t1 - t:.1f}s, questions {t2 - t1:.1f}s; numbers per place: {d.shape[1]}")
json.dump({"model": NAME, "rules": len(DOC), "numbers per place": d.shape[1], "questions": out}, open(f"found_{lang}.json", "w"), ensure_ascii=False, indent=1)

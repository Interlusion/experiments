"""Picks the example sentences from Tatoeba in which the words before "Bank"/"bank" tell which one is meant."""
import json, os, random, re, sys
DATA = os.environ.get("DATA", "data")
FILE = {"de": "deu", "en": "eng"}; WORD = {"de": "Bank", "en": "bank"}
SIT = {"de": r"\b(saß\w*|setz\w*|sitz\w*|Park|liegen|lag|schlief)\b", "en": r"\b(rivers?|swam|swim\w*|fish\w*|boat|lake|shore)\b"}
MONEY = {"de": r"\b(Geld|Konto|überfallen|Kredit\w*|Räuber|Ersparnisse|Dollar|Euro|arbeitet\w*)\b", "en": r"\b(money|account|loan|robbed|rob|deposit\w*|cash|savings|borrow\w*|dollars|works?|worked)\b"}
def lines(lang, seed):
    L = [l.rstrip("\n").split("\t", 2)[2] for l in open(f"{DATA}/{FILE[lang]}_sentences.tsv", encoding="utf8")]
    random.seed(seed); random.shuffle(L); return L
def pick(lang):
    G = [[], []]
    for s in lines(lang, 5):
        k = re.search(rf"\b{WORD[lang]}\b", s)
        if not k or len(s) > 140: continue
        x, y = (bool(re.search(p[lang], s[:k.start()])) for p in (SIT, MONEY))
        if x != y and not (re.search(SIT[lang], s) and re.search(MONEY[lang], s)): G[0 if x else 1].append(s)
    n = min(40, len(G[0]), len(G[1])); return [g[:n] for g in G]
if __name__ == "__main__":
    for lang in ("de", "en"):
        g = pick(lang); json.dump(g, open(f"bank_{lang}.json", "w"), ensure_ascii=False, indent=1); print(lang, [len(x) for x in g])

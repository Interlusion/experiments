"""The same machine with whole words, looking back one word."""

import json
import random

from book import book

result = {}
for lang in ("de", "en"):
    words = book(lang).split(" ")
    follows = {}
    for a, b in zip(words, words[1:]):
        follows.setdefault(a, []).append(b)
    starts = [b for a, b in zip(words, words[1:]) if a[-1] in ".!?" and b[0].isupper()]
    rnd = random.Random(1913)
    result[lang] = []
    for _ in range(5):
        out = [rnd.choice(starts)]
        while len(" ".join(out)) < 175 and out[-1] in follows:
            out.append(rnd.choice(follows[out[-1]]))
        result[lang].append(" ".join(out))
        print(lang, result[lang][-1])

with open("words.json", "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

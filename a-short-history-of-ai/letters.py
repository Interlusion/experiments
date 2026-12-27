"""The machine that looks back 0 to 6 letters: texts, share of real words, copies."""

import json
import random
import re

from book import book

WORD = r"[\w']+"


def chain(text, back):
    """For every run of `back` characters, all characters that follow it."""
    follows = {}
    for i in range(len(text) - back):
        follows.setdefault(text[i : i + back], []).append(text[i + back])
    return follows


def longest_copy(sample, text, start):
    size = start + 1
    while any(sample[i : i + size] in text for i in range(len(sample) - size + 1)):
        size += 1
    return size - 1


result = {}
for lang in ("de", "en"):
    text = book(lang)
    words = set(re.findall(WORD, text))
    starts = [m.end() for m in re.finditer(r"[.!?] (?=[A-ZÄÖÜ])", text)]
    print(lang, len(text), "characters", len(re.findall(WORD, text)), "words")
    result[lang] = []
    for back in range(7):
        follows = chain(text, back)
        rnd = random.Random(1913)

        def write(length):
            i = rnd.choice(starts)
            out = text[i : i + back]
            while len(out) < length:
                last = out[len(out) - back :]
                out += rnd.choice(follows[last]) if last in follows else " "
            return out

        long = re.findall(WORD, write(200_000))
        real = round(100 * sum(w in words for w in long) / len(long))
        texts = [re.sub(r"\s+\S*$", "", write(190)).strip() for _ in range(6)]
        copies = [longest_copy(write(150), text, back) for _ in range(60)]
        result[lang].append({"back": back, "real": real, "texts": texts[:5]})
        print(f"  {back} back: {real:3}% real words, longest copy {sum(copies) / 60:.0f}")

with open("letters.json", "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

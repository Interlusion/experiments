"""Byte pair encoding on two tongue twisters, round by round.

Find the two neighbours that stand side by side most often, join them
everywhere, start again. Merges stay inside a word, and in a tie the pair that
comes first in the text wins.
"""

from collections import Counter

TWISTERS = [
    "Peter Piper picked a peck of pickled peppers. A peck of pickled peppers Peter Piper picked.",
    "Fischers Fritz fischt frische Fische, frische Fische fischt Fischers Fritz.",
]


def join(word, left, right):
    out, i = [], 0
    while i < len(word):
        if word[i : i + 2] == [left, right]:
            out.append(left + right)
            i += 2
        else:
            out.append(word[i])
            i += 1
    return out


for text in TWISTERS:
    words = [list(word) for word in text.split(" ")]
    print(sum(map(len, words)), "characters:", text)
    for n in range(1, 100):
        pairs = Counter(pair for word in words for pair in zip(word, word[1:]))
        (left, right), times = max(pairs.items(), key=lambda item: item[1])
        if times < 2:
            break
        words = [join(word, left, right) for word in words]
        pieces = " ".join("|".join(word) for word in words)
        print(f"{n:3} {left}+{right} ({times} times), {sum(map(len, words))} pieces: {pieces}")

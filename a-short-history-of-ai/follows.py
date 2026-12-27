"""What follows two characters in the book: the table with "die" and "the"."""

import re
from collections import Counter

from book import book

for lang, pairs in {"de": (" d", "di", "ie"), "en": (" t", "th", "he")}.items():
    text = book(lang)
    for pair in pairs:
        places = [m.start() + 2 for m in re.finditer(f"(?={re.escape(pair)})", text)]
        counts = Counter(text[i] for i in places if i < len(text))
        top = ", ".join(f"{c!r} {100 * n / len(places):.0f}%" for c, n in counts.most_common(3))
        print(lang, repr(pair), len(places), "places:", top)

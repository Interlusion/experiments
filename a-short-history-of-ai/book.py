"""Alice in Wonderland as one line of plain text, English and German.

Downloads both books from Project Gutenberg into data/ on the first run.
Both are in the public domain: Lewis Carroll, 1865, and the translation by
Antonie Zimmermann, 1869.
"""

import re
import urllib.request
from pathlib import Path

BOOKS = {
    "en": (11, "Alice was beginning to get very tired"),
    "de": (19778, "Alice fing an sich zu langweilen"),
}
DATA = Path(__file__).parent / "data"


def book(lang):
    number, first_words = BOOKS[lang]
    file = DATA / f"{number}.txt"
    if not file.exists():
        DATA.mkdir(exist_ok=True)
        url = f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt"
        urllib.request.urlretrieve(url, file)
    text = file.read_text(encoding="utf-8-sig")

    # Only the story: no licence, title page, headings or pictures.
    text = text[text.index(first_words) : text.index("*** END")]
    text = re.sub(r"\[Illustration[^\]]*\]", " ", text).replace("_", "")
    text = re.sub(r"CHAPTER [IVXL]+\.?.*", "", text)
    text = re.sub(r"\s+", " ", text)
    end = "THE END" if lang == "en" else "End of Project Gutenberg"
    if end in text:
        text = text[: text.index(end)]

    # No quotation marks, brackets or dashes; apostrophes only inside a word.
    text = re.sub(r"[»«“”\"()\[\]*]", " ", text)
    text = text.replace("--", " ").replace("—", " ")
    text = text.replace("‘", "'").replace("’", "'")
    text = re.sub(r"(?<!\w)'|'(?!\w)", " ", text)
    text = re.sub(r"\s+", " ", text)
    return re.sub(r" ([,.;:!?])", r"\1", text).strip()

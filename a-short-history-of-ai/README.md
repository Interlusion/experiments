# A short history of AI

Measurements behind the post [A short history of AI: two roads, two winters and a guessing game](https://interlusion.dev/en/blog/a-short-history-of-ai/) ([German](https://interlusion.dev/blog/eine-kurze-geschichte-der-ki/)), online from 22 January 2027.

What does a machine write that has read one book and knows nothing else? It takes the last few letters, finds a random place in the book where they stand in the same order and copies the letter that follows. Claude Shannon did this by hand in 1948.

| Script | What it does |
| --- | --- |
| `book.py` | Downloads _Alice's Adventures in Wonderland_ in English and German from Project Gutenberg and cleans the text. The others use it. |
| `letters.py` | Writes texts that look back 0 to 6 letters. Counts how many words are in the book and how much is copied word for word. |
| `words.py` | The same with whole words, looking back one word. |
| `follows.py` | What follows " d", "di" and "ie" (or " t", "th" and "he") in the book. |

```sh
python3 letters.py   # about ten seconds
python3 words.py
python3 follows.py
```

**Result:** three letters back, 64 out of 100 German words are real and 76 out of 100 English ones. Six letters back it is nearly all of them, and the machine already copies stretches of 20 letters and more.

**Limits:** one book per language, and an old German translation at that. The texts in the post are the first five per setting with a fixed seed, nothing was picked by hand.

# What happens when AI reads a sentence?

Measurements behind the post [What happens when AI reads a sentence?](https://interlusion.dev/en/blog/what-happens-when-ai-reads-a-sentence/) ([German](https://interlusion.dev/blog/was-passiert-wenn-ki-einen-satz-liest/)), online from 19 February 2027.

| Script | What it does |
| --- | --- |
| `sentences.py` | Picks sentences from Tatoeba in which the words before _Bank_ / _bank_ tell which one is meant. |
| `cover.py` | Covers every combination of the words before _Bank_ / _bank_ in one ambiguous sentence and measures where the word ends up. |
| `context.py` | Puts another sentence in front of the ambiguous one and measures again. |
| `walk.py` | Follows _Hund_ or _bear_ through the 28 steps and lists the nearest words after each. |
| `guess.py` | Lists the most likely next words with their probabilities. |
| `model.py` | Loads Qwen3-0.6B and lets the others cover words: a covered word is there, but no other word can look at it. |

```sh
mkdir -p data && cd data
curl -O https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2
curl -O https://downloads.tatoeba.org/exports/per_language/deu/deu_sentences.tsv.bz2
bunzip2 *.bz2 && cd ..
uv run sentences.py
uv run cover.py de && uv run cover.py en
uv run context.py de && uv run context.py en
uv run walk.py de Hund 1 && uv run walk.py en bear 1
uv run guess.py de en
```

The model (1.5 GB) is downloaded on the first run. `walk.py` takes its words from the folder [`how-does-ai-know-that-dog-and-cat-are-related`](../how-does-ai-know-that-dog-and-cat-are-related/).

**Result:** "Er zählte im Park sein Geld auf der Bank" leaves the model undecided (0.12 on a scale from -1, the bench, to 1, the money bank). Without _Park_ the word moves to 0.60, without _Geld_ to -1.00. "Im Park auf der Bank" is clearly the bench (-0.91), "Auf der Bank im Park" stays undecided (0.13), because a word cannot look at what comes after it.

A sentence in front can settle it: with "Er überlegte, ob er einen Kredit braucht." the word moves to 0.65. It doesn't always work, see `context_*.json`.

**Limits:** One small model. The ambiguous sentences were picked by hand from about 15. The English scale rests on 16 sentences per kind only. In `cover_*.json` the values are listed in binary order: the first word is the highest digit, 1 means covered.

**Sentences:** [Tatoeba](https://tatoeba.org/), exports of 26 December 2026, [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). The sentences in `bank_*.json` are taken from it.

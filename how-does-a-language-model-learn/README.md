# How does a language model learn?

Measurements behind the post [How does a language model learn?](https://interlusion.dev/en/blog/how-does-a-language-model-learn/) ([German](https://interlusion.dev/blog/wie-lernt-ein-sprachmodell/)), online from 26 February 2027.

| Script | What it does |
| --- | --- |
| `tiny.py` | A tiny language model that guesses letters, and the sentences it learns from. |
| `train.py` | Trains it and keeps what it can do along the way: guesses on unseen sentences and sentences of its own. |
| `dials.py` | Finds three of its parameters that matter for two unfinished sentences and measures all 729 settings. |
| `measure.py` | What the trained model makes of a few beginnings, how much of its writing is copied, and how long trying out every parameter would take. |
| `chat.py` | Gives the same questions to Qwen3-0.6B before and after its second phase of learning. |

```sh
mkdir -p data out && cd data
curl -O https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2
curl -O https://downloads.tatoeba.org/exports/per_language/deu/deu_sentences.tsv.bz2
bunzip2 *.bz2 && cd ..
uv run train.py de && uv run train.py en
uv run dials.py de && uv run dials.py en
uv run measure.py de && uv run measure.py en
uv run chat.py base && uv run chat.py chat
```

**Result:** After 10,000 learning steps (48 minutes on a processor) the model guesses 68 out of 100 letters of unseen sentences. 96% of the words it writes in German exist, 99% in English. Nearly all the sentences are new, and hardly any makes sense: "Der Sinn des Lebens ist ein Denkmal im Kühlschrank." ("The meaning of life is a monument in the fridge.")

**Limits:** One training run per language, one size, letters instead of tokens. The three parameters were searched for, most of the others matter far less. Newer exports of the sentences and other processors give slightly different numbers.

**Sentences:** [Tatoeba](https://tatoeba.org/), exports of 26 December 2026, [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). The model's own sentences in `train_*.json` and `measure_*.json` can repeat some of them.

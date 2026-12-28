# How does AI know that dog and cat are related?

Measurements behind the post [How does AI know that dog and cat are related?](https://interlusion.dev/en/blog/how-does-ai-know-that-dog-and-cat-are-related/) ([German](https://interlusion.dev/blog/woher-weiss-ki-dass-hund-und-katze-verwandt-sind/)), online from 12 February 2027.

| Script | What it does |
| --- | --- |
| `count.py` | Counts which words stand within five words of each other and turns every word's row of counts into a place (200 numbers). |
| `neighbours.py` | The table and the first figure: how often _feed_, _drive_, _eat_ and others stand near a word. |
| `map.py` | The map: about 1,100 common words (`words.py`), laid out flat with UMAP, with names for the regions (`regions.py`). `cand_en.json` and `cand_de.json` are the candidate words by word class, tagged with spaCy. |
| `unknown.py` | Gives the counting program the word _tezgüino_ in four sentences and asks what it is like. |
| `table.py` | Looks up words in the table with which OpenAI's open model gpt-oss-20b starts (downloads 1.2 GB). |
| `inside.py` | Follows _Hund_ and _Bank_ through the 28 steps of a small open language model, Qwen3-0.6B. |
| `search.py` | Compares whole sentences in two small open search models. |

```sh
mkdir -p data && cd data
curl -O https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2
curl -O https://downloads.tatoeba.org/exports/per_language/deu/deu_sentences.tsv.bz2
bunzip2 *.bz2 && cd ..
for l in en de; do for s in count neighbours map unknown; do uv run $s.py $l; done; done
uv run table.py
uv run inside.py hund && uv run inside.py bank
uv run search.py
```

**Result:** From counted neighbours alone, _cat_ is the nearest of 16,430 words to _dog_, _violin_ to _piano_ and _cold_ to _hot_. After four sentences the program puts _tezgüino_ next to _beer_, _tequila_ and _whiskey_. Inside the language model, _Hund_ (dog) starts out next to _Mund_, _Hut_ and _Mond_ (mouth, hat, moon) and is next to _Katze_ (cat) after five steps.

**Limits:** Everyday sentences written by volunteers, many of them translations of each other. Word forms are counted separately, and the German guesses are rougher than the English ones, even with equally many sentences. In `inside.py` a word that takes several tokens is represented by its last one. A new download of the sentences changes the numbers a little.

**Sentences:** [Tatoeba](https://tatoeba.org/), exports of 26 December 2026, [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). The sentences in `bank_sentences.json` are taken from it.

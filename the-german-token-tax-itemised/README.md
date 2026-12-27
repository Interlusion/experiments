# The German token tax, itemised

Measurements behind the post [The German token tax, itemised](https://interlusion.dev/en/blog/the-german-token-tax-itemised/) ([German](https://interlusion.dev/blog/die-deutschsteuer-was-unsere-sprache-in-tokens-kostet/)), online from 8 January 2027.

How many more tokens does the same text take in German than in English?

| Script | What it does |
| --- | --- |
| `extract.py` | Turns the 39 post pairs of our blog into plain prose, by the same rules for both languages. Needs the source of the website, which is not public. |
| `compare.py` | Tokens per post and tokenizer. Result in `counts.json`. |
| `words.py` | Which words cost the extra tokens. |
| `tricks.py`, `compounds.py` | Do lower case, "ae" for "ä", or compounds written apart save tokens? |
| `news_1_until_2018.py`, `news_2_from_2019.py`, `news_3_result.py` | The same question on 22,375 sentence pairs of the WMT news test sets, split by the language of the original. Run them in this order. |

The tokenizer files belong to their makers and are not in this repository. Put each `tokenizer.json` (for Teuken `tokenizer.model`) into `tok/<name>/`:

| Name | Repository on Hugging Face |
| --- | --- |
| `llama4` | `unsloth/Llama-4-Scout-17B-16E-Instruct` |
| `mistralL4` | `mistralai/Mistral-Large-4-1T-A52B` |
| `gemma4` | `google/gemma-4-31B-it` |
| `qwen4` | `Qwen/Qwen4-35B-A3B` (folder `tokenizer-compat/`) |
| `deepseek41` | `deepseek-ai/DeepSeek-V4.1-Flash-1214` |
| `teuken` | `openGPT-X/Teuken-7B-instruct-v0.6` |
| `llammlein` | `LSX-UniWue/LLaMmlein_1B` |

`qwen3`, `glm54` and `pharia` were measured too but are not in the post. Remove them from the list in `tokenizers_used.py` if you don't need them.

**Result:** German takes 23 percent more tokens than English with the tokenizer of GPT-4o, 45 percent with that of GPT-4 and 90 percent with that of GPT-2. LLäMmlein, trained on German, takes 28 percent fewer.

**Limits:** one blog, 39 pairs, 36 of them written in English first. The news texts show that the direction of translation matters: it adds about 7 percent.

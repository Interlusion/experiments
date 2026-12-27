# What is a token?

Measurements behind the post [What is a token? The idea that launched The Times](https://interlusion.dev/en/blog/what-is-a-token/) ([German](https://interlusion.dev/blog/was-ist-ein-token/)), online from 12 January 2027.

| Script | What it does |
| --- | --- |
| `tokens.py` | Cuts the sentences and words of the post into tokens and shows their numbers in the list. |
| `merge.py` | Builds a small list from a tongue twister, the way a tokenizer learns its list from a mountain of text. |

```sh
uv run tokens.py
python3 merge.py
```

**Result:** _strawberry_ is a single token with the number 101830, _Erdbeere_ takes three. The tongue twister gives _pick_ and _ed_ after six rounds, and _fisch_ and _t_ after twelve.

**Limits:** OpenAI's encoding `o200k_base`, the newest one it has published. Other providers cut differently. How many tokens whole texts take is counted in [`the-german-token-tax-itemised`](../the-german-token-tax-itemised/).

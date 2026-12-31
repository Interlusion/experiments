# Why does AI make things up?

Measurements behind the post [Why does AI make things up?](https://interlusion.dev/en/blog/why-does-ai-make-things-up/) ([German](https://interlusion.dev/blog/warum-erfindet-ki-dinge/)), online from 28 January 2027.

| Script | What it does |
| --- | --- |
| `people.py` | Who the models are asked about, and how. One of the people, a chemist, is made up. |
| `ask.py` | Asks for a year of birth 100 times and counts the answers. The same again with permission not to know, with a note that has the answer or lacks it, without the request to be brief (`open`), and with thinking. |
| `odds.py` | Reads the chance of every year straight from the model, without drawing. |

```sh
uv run ask.py small de && uv run ask.py small en
TIMES=50 uv run ask.py small de open && TIMES=50 uv run ask.py small en open
uv run ask.py small de thinking && uv run ask.py small en thinking
TIMES=50 uv run ask.py large de && TIMES=50 uv run ask.py large en
uv run odds.py small
```

`small` is [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B), `large` is [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B). Both run on a processor. A question takes half a minute to two minutes.

**Result:** Asked in English, the small model names 1879 for Einstein 100 times out of 100, and 42 different years for the chemist who never existed. It never says that it doesn't know. In German it names 1929 for Claude Shannon 100 times out of 100. He was born in 1916, and in English it gets that right every time.

Told "If you do not know, say so", the small model ignores it. The large one does what it should in English: it still knows Einstein and admits that it doesn't know the chemist, 50 times out of 50 each. In German it then claims not to know Einstein either, 50 times out of 50, and still guesses for the chemist 36 times.

**Limits:** Two small models of one family, one wording per language, the sampling their makers recommend. Large chatbots know far more and guess less often. Another seed or another batch size gives slightly different counts. A script that finds finished questions in its result file skips them, so delete the file for a fresh run.

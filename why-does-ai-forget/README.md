# Why does AI forget?

Measurements behind the post [Why does AI forget?](https://interlusion.dev/en/blog/why-does-ai-forget/) ([German](https://interlusion.dev/blog/warum-vergisst-ki/)), online from 1 February 2027.

| Script | What it does |
| --- | --- |
| `talk.py` | The conversation: somebody gives her name, says that she can't eat nuts, and then talks about cooking. |
| `window.py` | Lets the conversation grow while the window stays at 150 tokens, and asks for the name after every round. |
| `cache.py` | Reads a conversation of 4,000 tokens once from the start and once with the KV cache of the first 3,800, and compares time and answer. |
| `summary.py` | Has the conversation summed up 20 times and counts which details survive. |

```sh
uv run window.py small de && uv run window.py small en
uv run cache.py small de && uv run cache.py small en
uv run window.py large de && uv run window.py large en
uv run summary.py large de && uv run summary.py large en
```

`small` is [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B), `large` is [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B). Both run on a processor, the large one takes some minutes.

**Result:** As long as the greeting is in the window, the model gets the name right 20 times out of 20. From the round in which it drops out it is 0 out of 20. In German both models then call the woman "Kartoffelsuppe" (potato soup), 20 times out of 20.

In the summaries, the small model mostly leaves out that she can't eat nuts (19 of 20 in German, 13 of 20 in English). The large one gets it right every time in English and writes the opposite in 14 of 20 German ones.

Reading 4,000 tokens from the start takes 16 seconds on our machine. With the KV cache of the first 3,800 it takes 1.3 seconds, and the answer is the same.

**Limits:** One conversation, written by us, and small models. Dropping the oldest round is the simplest way to deal with a full window; real apps stop or sum up instead.

# What is an AI agent?

Measurements behind the post [What is an AI agent?](https://interlusion.dev/en/blog/what-is-an-ai-agent/) ([German](https://interlusion.dev/blog/was-ist-ein-ki-agent/)), online from 8 February 2027.

| Script | What it does |
| --- | --- |
| `kitchen.py` | The task, the tools and the program that carries them out. Also decides whether a shopping list is right. |
| `agent.py` | The agent: a language model and a loop. Runs the same task 20 times and counts what ends up on the shopping list. |
| `recount.py` | Counts the saved runs again, after a change to the way of judging. |

```sh
uv run agent.py large de exact            # recipe, pantry, shopping list
uv run agent.py large de exact minus      # plus a tool that subtracts
uv run agent.py large de exact compare    # plus a tool that compares recipe and pantry
uv run agent.py large de open compare     # the same, without being told where to look
RUNS=10 uv run agent.py large de exact think   # the first three tools, with thinking (half an hour)
```

`en` instead of `de` does the same in English. `large` is [Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B), `small` is [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B). A case takes two to three minutes on a processor and about 9 GB of memory. `RUNS` and `AT_ONCE` set the number of attempts and how many run side by side.

**Result:** right shopping lists out of 20.

| Tools | German | English |
| --- | --- | --- |
| recipe, pantry, shopping list | 0 | 0 |
| plus one that subtracts what the model hands it | 0 | 0 |
| plus one that compares recipe and pantry by itself | 20 | 20 |
| the same, without being told where to look | 0 | 20 |

With thinking and only the first three tools, 9 of 10 German lists were right (English not measured).

With the subtracting tool the model loses the leek while copying the recipe, 40 times out of 40. The sum is right, the input isn't.

**Limits:** One task, made up by us, and a small model. The program carries out one tool per turn. Other wordings of the task or of the tools' answers give other results. Frontier models were not tested.

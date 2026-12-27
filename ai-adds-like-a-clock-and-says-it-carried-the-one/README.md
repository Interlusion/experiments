# AI adds like a clock and says it carried the one

Measurements behind the post [AI adds like a clock and says it carried the one](https://interlusion.dev/en/blog/ai-adds-like-a-clock-and-says-it-carried-the-one/) ([German](https://interlusion.dev/blog/eins-im-sinn-wie-ki-wirklich-addiert/)), online from 31 December 2026. Made on 24 December 2026.

## What was measured

**1. Reading numbers off dials.** Language models store the numbers 0 to 99 as if on several clock faces at once: one with 100 positions, faster ones with 10, 5 and 2. A regression learns these dials from 90 numbers and reads the other 10. Exactly right, in percent:

| Model        | 100  | 10   | 100, 10 | 10, 5, 2 | 100, 10, 5, 2 | control 100, 11, 7, 3 |
| ------------ | ---- | ---- | ------- | -------- | ------------- | --------------------- |
| GPT-2        | 44.4 | 8.5  | 79.8    | 10.1     | 98.9          | 14.6                  |
| GPT-2 XL     | 54.6 | 5.2  | 82.9    | 9.3      | 95.9          | 27.0                  |
| Pythia 1.4B  | 28.3 | 11.6 | 83.2    | 11.1     | 98.5          | 40.2                  |
| Pythia 6.9B  | 26.9 | 3.9  | 56.9    | 11.2     | 89.6          | 31.6                  |
| Llama 3.2 1B | 45.6 | 9.2  | 94.3    | 10.4     | 98.9          | 34.2                  |
| Llama 3.1 8B | 26.9 | 9.0  | 90.0    | 8.2      | 98.9          | 33.1                  |
| OLMo 2 7B    | 40.1 | 7.3  | 93.8    | 8.3      | 98.0          | 24.6                  |

With the rows shuffled among the numbers, all four dials together read 0 to 2 percent.

**2. A network that learns to add.** A one-layer transformer with 212,864 parameters learns a + b modulo 59 from 1,392 of the 3,481 sums. It knows those by heart after 100 steps. It gets the other 2,089 right only after about 7,000 steps, when its number table has arranged itself into three dials. Five smaller networks with other random starts did the same with other dials.

## Run it

```sh
uv sync
uv run fetch_numbers.py   # the number rows of seven models from Hugging Face, about 15 MB as saved
uv run read_dials.py      # table 1 with its controls, half a minute
uv run analyse.py         # checks the saved networks, a few seconds
uv run export_figure.py   # the data of the post's figure
uv run train.py           # trains the network again, about eight minutes on two CPU threads
```

`train.py --width 64 --seed 1` (up to 5) trains the small networks. New runs get the prefix `new_` and don't overwrite the saved ones. The large network trains on two threads, so a repeat with the same seed differs a little: at step 1,000 it had 20.1, 19.6 and 20.5 percent of the unseen sums right in three runs.

## What is where

- `runs/`: the six trained networks (`.pt`) with their training log and number table every 100 steps (`.npz`).
- `data/`: the number rows of the seven models. Not in the repository, because they are parts of other people's models. `fetch_numbers.py` downloads them.
- `out/`: results, not in the repository.

## Limits

- Table 1 shows how numbers are stored at the input of the first layer. It does not show how a model adds.
- The periods 100, 10, 5 and 2 come from Kantamneni and Tegmark. They were not searched for.
- The dial of 100 can't be told apart from a smooth curve over 0 to 99.
- Six networks, one modulus, one share of practised sums.

## Credits

The set-up of the network follows Nanda et al., [Progress measures for grokking via mechanistic interpretability](https://arxiv.org/abs/2301.05217) (2023). The dials in language models were found by Kantamneni and Tegmark, [Language Models Use Trigonometry to Do Addition](https://arxiv.org/abs/2502.00873) (2025).

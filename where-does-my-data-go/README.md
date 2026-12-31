# Where does my data go?

Measurements behind the post [Where does my data go?](https://interlusion.dev/en/blog/where-does-my-data-go/) ([German](https://interlusion.dev/blog/wohin-gehen-meine-daten/)), online from 11 February 2027.

| Script | What it does |
| --- | --- |
| `tiny.py` | The tiny language model of [part 5](../how-does-a-language-model-learn/), unchanged. |
| `secret.py` | Lets it go on learning with five made-up secrets among its sentences, each of them 0 to 300 times, and then asks how likely it thinks each of the 10,000 possible codes is. |
| `offline.py` | Asks an open model for a private email on a computer without a network. |

`secret.py` starts from the trained model of part 5 and needs the same sentences. Follow the commands [there](../how-does-a-language-model-learn/README.md) up to `train.py`, then:

```sh
export DATA=../how-does-a-language-model-learn/data OUT=../how-does-a-language-model-learn/out
for round in 1 2; do for times in 0 1 3 10 30 100 300; do uv run secret.py en $times $round; done; done
```

`de` instead of `en` does the same in German. One case takes one to two minutes on a processor.

**Result:** place of the right code among 10,000, in the middle of ten secrets, and how many of the ten the model writes out by itself.

| Read | German | Written out | English | Written out |
| --- | --- | --- | --- | --- |
| never | 3,803 | 0 | 4,252 | 0 |
| once | 3,811 | 0 | 3,901 | 0 |
| 3 times | 3,369 | 0 | 2,915 | 0 |
| 10 times | 2,826 | 0 | 1,747 | 0 |
| 30 times | 675 | 0 | 135 | 0 |
| 100 times | 4 | 2 | 1 | 3 |
| 300 times | 1 | 10 | 1 | 10 |

The figure in the post shows the first secret of round 1 (`secret_*_1.json`). There the place is the attempt on which a thief finds the PIN who tries the model's list from top to bottom.

`offline.py` writes three emails per language without a network. All of them have the point right, not all of them sound right.

**Limits:** One tiny model that guesses letters, 200 further learning steps, and the secrets come at the very end of its learning. Large models remember more. From GPT-2, texts came out again that had stood in a single document, some of them many times in it ([Carlini and others](https://arxiv.org/abs/2012.07805)).

**Sentences:** [Tatoeba](https://tatoeba.org/), exports of 26 December 2026 for the first training and of 30 December 2026 for what came after, [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

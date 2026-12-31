# How does AI know my documents?

Measurements behind the post [How does AI know my documents?](https://interlusion.dev/en/blog/how-does-ai-know-my-documents/) ([German](https://interlusion.dev/blog/woher-kennt-ki-meine-dokumente/)), online from 4 February 2027.

| File             | What it is                                                                                                                                                                                                |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rules.py`       | Twelve made-up house rules in English and German, fixed before the questions were written.                                                                                                                |
| `questions.json` | Forty questions tenants ask, written by an AI that didn't know the rules, and which rule answers each. That was set before anything was measured. Numbers 41 and 42 were added later and are in no count. |
| `find.py`        | Looks for the right rule twice: by meaning, with an embedding model, and by shared words, with BM25.                                                                                                      |
| `answer.py`      | Lets a small language model answer from the three rules that were found, with and without leave to say that nothing is there.                                                                             |
| `tips.py`        | Checks the post's advice: other words, an outdated rule, questions about the whole document. Its output is in `tips_*.txt`.                                                                               |

```sh
uv run find.py de            # writes found_de.json
uv run answer.py de three 5  # five answers per question, writes said_de_three_5.json
uv run answer.py de leave 5
uv run answer.py de three 20 35 2 15 19 41  # the questions of the figure
uv run answer.py de old 20 35 # an outdated rule below the valid one, `older` puts it on top
uv run tips.py de
```

`en` instead of `de` does the same in English. The search takes seconds, 200 answers take about seven minutes on a processor.

**Result of the search,** right rule for the 13 questions that have one:

|                       | German: map | German: words | English: map | English: words |
| --------------------- | ----------- | ------------- | ------------ | -------------- |
| first                 | 11          | 9             | 12           | 10             |
| among the first three | 12          | 9             | 13           | 11             |

**Result of the answers:** 18 questions have nothing to do with the rules, which makes 90 answers per case. So often the small model admits that the rules are silent:

|                                         | German | English |
| --------------------------------------- | ------ | ------- |
| "Answer only from the house rules"      | 17     | 23      |
| and "If the answer isn't there, say so" | 77     | 51      |

With that leave it also misses rules that are there, such as the quiet hours for loud music in German.

The first row was read by hand, the second one was counted with a list of phrases.

**Limits:** One short document, forty questions, one small model of each kind. The split into answered and unanswered questions is ours. Larger models read much better, but they too only see what the search brings.

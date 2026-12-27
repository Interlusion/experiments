# Did your AI get worse, or was it luck?

Measurements behind the post [Did your AI get worse, or was it luck?](https://interlusion.dev/en/blog/did-your-ai-get-worse-or-was-it-luck/) ([German](https://interlusion.dev/blog/ist-ihre-ki-schlechter-geworden-oder-war-es-zufall/)), online from 15 January 2027.

The statistics behind the post: 47 of 50 test runs pass, after the model update only 42. Is that a step back?

| Script | What it does |
| --- | --- |
| `two_batches.py` | 47 and 42 of 50 in several tests, and how often an unchanged system differs by five or more. |
| `runs_needed.py` | How many runs it takes to notice a loss, and the exact power of the verdict. |
| `acceptance_gate.py` | The example of the ISTQB syllabus (601 cases, 589 must pass) and sampling plans that name two rates. |
| `agreement.py` | Checks that the verdict and the interval shown in the post's figure don't contradict each other. |
| `rates.py` | Shared functions. |

```sh
uv run two_batches.py
```

**Result:** an unchanged system that passes 89 percent of the time differs by five or more in 15 of 100 such comparisons. To notice a drop from 94 to 84 percent reliably takes about 150 runs before and after.

**Limits:** the runs are treated as independent. Related test cases make the error bars wider than calculated here.

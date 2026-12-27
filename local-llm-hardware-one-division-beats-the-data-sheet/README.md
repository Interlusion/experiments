# Local LLM hardware: one division beats the data sheet

Measurements behind the post [Local LLM hardware: one division beats the data sheet](https://interlusion.dev/en/blog/local-llm-hardware-one-division-beats-the-data-sheet/) ([German](https://interlusion.dev/blog/lokale-ki-eine-division-schlaegt-das-datenblatt/)), online from 19 January 2027.

Memory bandwidth divided by the gigabytes read per token gives the highest possible speed of a local model. How close do published measurements come?

**Nothing was measured by us.** All speeds come from others, and `rows.json` names the source of each: the llama.cpp discussions [4167](https://github.com/ggml-org/llama.cpp/discussions/4167), [15013](https://github.com/ggml-org/llama.cpp/discussions/15013), [15021](https://github.com/ggml-org/llama.cpp/discussions/15021) and [15396](https://github.com/ggml-org/llama.cpp/discussions/15396), the folder `benches/` of llama.cpp, and `tristanbes/m5-ultra-llm-bench`.

| Script | What it does |
| --- | --- |
| `rule.py` | Fits the rule "0.9 × bandwidth plus 4 ms" on Llama 2 7B and tests it on the other models. Needs only `rows.json`. |
| `calculator.py` | What the post's calculator answers for its machines and models. Needs no data. |
| `bound.py` | Reads the measurements from the saved sources and writes `rows.json`. |
| `conversation.py` | The same rule with a long conversation in memory. |
| `page_text.py` | Turns a saved discussion page into the text that `bound.py` reads. |

`bound.py` and `conversation.py` expect the sources of 24 December 2026 in `data/`: the discussions as `d4167.txt` and so on, `dgx-spark.md`, `mac-m2-ultra.md`, and the JSONL file as `m5u_long.jsonl`. The pages change, so later copies may need changes to the patterns.

**Result:** 146 measurements, none above the bound. The rule from Llama 2 7B is within 20 percent for all 14 measurements of other dense models, and for 46 percent of those with mixture-of-experts models.

**Limits:** too pessimistic for graphics cards, too optimistic for older Macs.

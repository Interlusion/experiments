# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken==0.14.0", "tokenizers==0.23.3", "sentencepiece==0.2.3", "sacrebleu==2.6.0"]
# ///
"""WMT news test sets from 2019 on are one-directional: en-de = English originals, de-en = German originals."""

import json
import math
import subprocess

from tokenizers_used import load

T = load(
    [
        "GPT-4 (cl100k)",
        "GPT-4o…5 (o200k)",
        "Llama 4",
        "Mistral Large 4",
        "Gemma 4",
        "Qwen4",
        "DeepSeek V4.1",
        "Teuken 7B",
        "LLäMmlein",
    ]
)


def seg(ts, lp, side):
    r = subprocess.run(
        ["sacrebleu", "-t", ts, "-l", lp, "--echo", side], capture_output=True, text=True
    )
    return r.stdout.rstrip("\n").split("\n") if r.stdout.strip() else []


tot = json.load(open("wmt.json"))
new = {"en": ([], []), "de": ([], [])}
o = T["GPT-4o…5 (o200k)"]
for ts in ["wmt19", "wmt20", "wmt21", "wmt22"]:
    for lp, ol in (("en-de", "en"), ("de-en", "de")):
        for refside in ("ref", "ref:refB", "ref:A", "ref:B"):
            s, r = seg(ts, lp, "src"), seg(ts, lp, refside)
            if s and len(s) == len(r):
                break
        else:
            print(ts, lp, "no", len(s), len(r))
            continue
        e, d = (s, r) if ol == "en" else (r, s)
        new[ol][0].extend(e)
        new[ol][1].extend(d)
        E, D = "\n".join(e), "\n".join(d)
        print(
            ts,
            refside,
            "orig",
            ol,
            len(e),
            "chars %.3f words %.3f o200k %.3f"
            % (len(D) / len(E), len(D.split()) / len(E.split()), len(o.ids(D)) / len(o.ids(E))),
            flush=True,
        )
json.dump(new, open("wmt2.json", "w"), ensure_ascii=False)


def tab(name, c):
    print("##", name, {k: len(v[0]) for k, v in c.items()})
    f = {
        "chars": len,
        "words": lambda x: len(x.split()),
        **{n: (lambda x, t=t: len(t.ids(x))) for n, t in T.items()},
    }
    for n, g in f.items():
        a, b = (g("\n".join(c[k][1])) / g("\n".join(c[k][0])) for k in ("en", "de"))
        L = math.sqrt(a * b)
        if n == "chars":
            LC = L
        print(
            f"{n:20} EN-born {a:.3f}  DE-born {b:.3f}  middle {L:.3f}  padding {math.sqrt(a / b):.3f}  tokenizer share {L / LC if n != 'words' else 0:.3f}"
        )


allc = {k: (tot[k][0] + new[k][0], tot[k][1] + new[k][1]) for k in ("en", "de")}
tab("2014-2018", tot)
tab("2019-2022", new)
tab("all", allc)

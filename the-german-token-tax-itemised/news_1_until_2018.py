# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken==0.14.0", "tokenizers==0.23.3", "sentencepiece==0.2.3", "sacrebleu==2.6.0"]
# ///
"""Does the direction of translation matter? WMT news test sets, en-de, split by original language."""

import json
import subprocess

from tokenizers_used import load

T = load(
    ["GPT-4 (cl100k)", "GPT-4o…5 (o200k)", "Mistral Large 4", "Gemma 4", "Teuken 7B", "LLäMmlein"]
)


def seg(ts, lp, ol, side):
    r = subprocess.run(
        ["sacrebleu", "-t", ts, "-l", lp, "--origlang", ol, "--echo", side],
        capture_output=True,
        text=True,
    )
    return r.stdout.strip().split("\n") if r.stdout.strip() else []


tot = {}
for ts in ["wmt14/full", "wmt15", "wmt16", "wmt17", "wmt18"]:
    for ol in ["en", "de"]:
        s = seg(ts, "en-de", ol, "src")
        r = seg(ts, "en-de", ol, "ref")
        if len(s) != len(r) or not s:
            print(ts, ol, "?", len(s), len(r))
            continue
        a, b = tot.setdefault(ol, ([], []))
        a += s
        b += r
        e, d = "\n".join(s), "\n".join(r)
        o = T["GPT-4o…5 (o200k)"]
        print(
            ts,
            "orig",
            ol,
            len(s),
            "chars %.3f words %.3f o200k %.3f"
            % (len(d) / len(e), len(d.split()) / len(e.split()), len(o.ids(d)) / len(o.ids(e))),
            flush=True,
        )
json.dump(tot, open("wmt.json", "w"), ensure_ascii=False)
for ol, (a, b) in tot.items():
    e, d = "\n".join(a), "\n".join(b)
    print(
        "ALL orig",
        ol,
        len(a),
        "chars %.3f words %.3f" % (len(d) / len(e), len(d.split()) / len(e.split())),
        {n: round(len(t.ids(d)) / len(t.ids(e)), 3) for n, t in T.items()},
    )

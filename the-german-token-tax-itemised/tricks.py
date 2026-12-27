# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken==0.14.0", "tokenizers==0.23.3", "sentencepiece==0.2.3"]
# ///
import json
import re

from tokenizers_used import load

P = json.load(open("corpus.json"))
T = load(
    [
        "GPT-2",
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
EN = ["\n\n".join(p["en"]) for p in P]
DE = ["\n\n".join(p["de"]) for p in P]
tr = lambda m: lambda t: t.translate(str.maketrans(m))
aeoe = tr({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"})
aou = tr({"ä": "a", "ö": "o", "ü": "u", "Ä": "A", "Ö": "O", "Ü": "U", "ß": "s"})
quot = tr({"„": '"', "“": '"', "‚": "'", "‘": "'"})
low = str.lower


def midlow(t):  # capitalised words inside a sentence, first letter only
    return re.sub(r"(?<=[a-zäöüß,;„)] )([A-ZÄÖÜ])(?=[a-zäöüß]+)", lambda m: m[1].lower(), t)


def sent(t):  # sentence starts lower-cased
    return re.sub(
        r'(^|(?<=[.!?:] )|(?<=[„"]))([A-ZÄÖÜ])(?=[a-zäöüß])', lambda m: m[2].lower(), t, flags=re.M
    )


ge = tr({})
print(
    "umlauts+ß per 100 chars DE",
    100 * sum(len(re.findall("[äöüÄÖÜß]", t)) for t in DE) / sum(map(len, DE)),
)
rows = [
    ("DE ae/oe/ue/ss", aeoe, DE),
    ("DE a/o/u/s (counterfactual)", aou, DE),
    ("DE straight quotes", quot, DE),
    ("DE all lower-case", low, DE),
    ("DE nouns lower (mid-sentence)", midlow, DE),
    ("DE sentence starts lower", sent, DE),
    ("EN all lower-case", low, EN),
    ("EN sentence starts lower", sent, EN),
    ("DE no spaces? glue pairs", None, None),
]
base = {n: (sum(len(t.ids(x)) for x in EN), sum(len(t.ids(x)) for x in DE)) for n, t in T.items()}
print("%-32s" % "", *[f"{n[:12]:>12}" for n in T])
print("%-32s" % "tax", *[f"{base[n][1] / base[n][0] - 1:12.3f}" for n in T])
for name, f, c in rows:
    if not f:
        continue
    i = 0 if c is EN else 1
    print(
        "%-32s" % name,
        *[f"{sum(len(t.ids(f(x))) for x in c) / base[n][i] - 1:12.3f}" for n, t in T.items()],
    )

# /// script
# requires-python = ">=3.12"
# dependencies = ["tokenizers==1.0.1"]
# ///
"""Bytes and words per token with DeepSeek V4's own tokenizer on a few texts."""

import sys

from tokenizers import Tokenizer

t = Tokenizer.from_file(sys.argv[1]).compile()
for f in sys.argv[2:]:
    s = open(f, encoding="utf8", errors="replace").read()
    n = len(t.encode(s, add_special_tokens=False).ids)
    w = len(s.split())
    print(
        f.split("/")[-1],
        "tokens",
        n,
        "bytes/token %.2f" % (len(s.encode()) / n),
        "words/token %.2f" % (w / n),
        "bytes/word %.2f" % (len(s.encode()) / w),
    )

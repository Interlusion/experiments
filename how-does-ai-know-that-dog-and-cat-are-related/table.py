# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy","tiktoken"]
# ///
"""Looks up words in the table with which OpenAI's open model gpt-oss-20b starts: 2,880 numbers for every entry of the list."""
import json, os, struct, sys, urllib.request
import numpy as np, tiktoken
DATA = os.environ.get("DATA", "data"); FILE = f"{DATA}/gpt_oss_table.bin"
URL = "https://huggingface.co/openai/gpt-oss-20b/resolve/main/model-00002-of-00002.safetensors"
def part(a, b): return urllib.request.urlopen(urllib.request.Request(URL, headers={"Range": f"bytes={a}-{b}", "User-Agent": "python"}))
if not os.path.exists(FILE):  # only this one table of 1.2 GB, not the whole model
    n = struct.unpack("<Q", part(0, 7).read())[0]; a, b = json.loads(part(8, 7 + n).read())["model.embed_tokens.weight"]["data_offsets"]
    with open(FILE, "wb") as f, part(8 + n + a, 7 + n + b) as r:
        while c := r.read(1 << 22): f.write(c)
raw = np.memmap(FILE, dtype=np.uint16, mode="r", shape=(201088, 2880)); enc = tiktoken.get_encoding("o200k_base")
def numbers(ids): return (np.asarray(raw[ids]).astype(np.uint32) << 16).view(np.float32)
mean = np.mean([numbers(slice(i, i + 10000)).sum(0) for i in range(0, 199998 - 199998 % 10000, 10000)], 0) / 10000
for lang, ask in (("en", ["raspberry", "dog", "piano"]), ("de", ["Hund", "Katze", "König"])):
    words = json.load(open(f"map_{lang}.json"))["words"]; one = [w for w in words if len(enc.encode(" " + w)) == 1]
    A = numbers([enc.encode(" " + w)[0] for w in one]) - mean; A /= np.linalg.norm(A, axis=1, keepdims=True); print(lang, len(one), "of", len(words), "words are a single token")
    for q in ask:
        z = A @ A[one.index(q)]; o = [one[i] for i in np.argsort(-z) if one[i] != q]; print(f"  {q} {enc.encode(' ' + q)}: {', '.join(o[:8])}")
        for a, b in (("raspberry", "strawberry"), ("dog", "cat"), ("Hund", "Katze")):
            if a == q: print(f"    {b} is number {o.index(b) + 1} of {len(o)}")

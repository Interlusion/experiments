"""Downloads the rows of the token embedding for the numbers 0 to 99 of seven open language models.

Only those rows are read, by HTTP range request, not the whole model. They land in data/, which is
not in the repository: the rows are parts of other people's models.
"""

import json
import pathlib
import struct
import urllib.error
import urllib.request

import numpy as np

HUB = "https://huggingface.co"
DATA = pathlib.Path(__file__).parent / "data"

# name: (repository, tensor, what stands before a number in the vocabulary)
MODELS = {
    "gpt2": ("openai-community/gpt2", "wte.weight", "Ġ"),
    "gpt2xl": ("openai-community/gpt2-xl", "wte.weight", "Ġ"),
    "pythia1b": ("EleutherAI/pythia-1.4b", "gpt_neox.embed_in.weight", "Ġ"),
    "pythia7b": ("EleutherAI/pythia-6.9b", "gpt_neox.embed_in.weight", "Ġ"),
    "llama32_1b": ("unsloth/Llama-3.2-1B", "model.embed_tokens.weight", ""),
    "llama31_8b": ("unsloth/Meta-Llama-3.1-8B", "model.embed_tokens.weight", ""),
    "olmo2_7b": ("allenai/OLMo-2-1124-7B", "model.embed_tokens.weight", ""),
}


def get(url, first=None, last=None):
    headers = {} if first is None else {"Range": f"bytes={first}-{last}"}
    request = urllib.request.Request(url, headers=headers)
    return urllib.request.urlopen(request, timeout=60).read()


def shard_of(repo, tensor):
    """The file that holds the tensor. Small models have a single file and no index."""
    try:
        index = get(f"{HUB}/{repo}/resolve/main/model.safetensors.index.json")
    except urllib.error.HTTPError:
        return "model.safetensors"
    return json.loads(index)["weight_map"][tensor]


def rows(repo, tensor, ids):
    url = f"{HUB}/{repo}/resolve/main/{shard_of(repo, tensor)}"
    length = struct.unpack("<Q", get(url, 0, 7))[0]
    info = json.loads(get(url, 8, 7 + length))[tensor]
    kind, size = {"F32": ("<f4", 4), "F16": ("<f2", 2), "BF16": ("<u2", 2)}[info["dtype"]]
    width = info["shape"][1] * size
    base = 8 + length + info["data_offsets"][0]
    out = []
    for i in ids:
        raw = np.frombuffer(get(url, base + i * width, base + (i + 1) * width - 1), kind)
        if info["dtype"] == "BF16":
            raw = (raw.astype("<u4") << 16).view("<f4")
        out.append(raw.astype("f8"))
    return np.stack(out)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for name, (repo, tensor, prefix) in MODELS.items():
        path = DATA / f"{name}.npy"
        if path.exists():
            print(name, "is there already")
            continue
        vocab = json.loads(get(f"{HUB}/{repo}/resolve/main/tokenizer.json"))["model"]["vocab"]
        found = rows(repo, tensor, [vocab[prefix + str(n)] for n in range(100)])
        np.save(path, found)
        print(name, found.shape, flush=True)

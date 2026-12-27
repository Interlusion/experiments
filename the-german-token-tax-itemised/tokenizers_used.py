"""The tokenizers. Their files belong in tok/<name>/, see README.md."""

import sentencepiece as spm
import tiktoken
from tokenizers import Tokenizer


class TT:
    def __init__(s, n):
        s.e = tiktoken.get_encoding(n)

    def ids(s, t):
        return s.e.encode_ordinary(t)

    def pieces(s, t):
        return [s.e.decode_single_token_bytes(i) for i in s.ids(t)]


class HF:
    def __init__(s, d):
        s.t = Tokenizer.from_file(f"tok/{d}/tokenizer.json")

    def ids(s, t):
        return s.t.encode(t, add_special_tokens=False).ids

    def pieces(s, t):
        e = s.t.encode(t, add_special_tokens=False)
        return [t[a:b] for a, b in e.offsets]


class SP:
    def __init__(s, d):
        s.s = spm.SentencePieceProcessor(model_file=f"tok/{d}/tokenizer.model")

    def ids(s, t):
        return s.s.encode(t)

    def pieces(s, t):
        return s.s.encode_as_pieces(t)


SPEC = [
    ("GPT-2", lambda: TT("gpt2"), 50257),
    ("GPT-4 (cl100k)", lambda: TT("cl100k_base"), None),
    ("GPT-4o…5 (o200k)", lambda: TT("o200k_base"), None),
    ("Llama 4", lambda: HF("llama4"), None),
    ("Mistral Large 4", lambda: HF("mistralL4"), None),
    ("Gemma 4", lambda: HF("gemma4"), None),
    ("Qwen3", lambda: HF("qwen3"), None),
    ("Qwen4", lambda: HF("qwen4"), None),
    ("DeepSeek V4.1", lambda: HF("deepseek41"), None),
    ("GLM-5.4", lambda: HF("glm54"), None),
    ("Pharia (Aleph Alpha)", lambda: HF("pharia"), None),
    ("Teuken 7B", lambda: SP("teuken"), None),
    ("LLäMmlein", lambda: HF("llammlein"), None),
]


def load(names=None):
    return {n: f() for n, f, _ in SPEC if not names or n in names}


def vocab(t):
    return (
        t.e.n_vocab
        if isinstance(t, TT)
        else t.t.get_vocab_size()
        if isinstance(t, HF)
        else t.s.get_piece_size()
    )

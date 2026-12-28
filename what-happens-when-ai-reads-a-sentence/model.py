"""The small open language model Qwen3-0.6B, with a switch to cover words: a covered word is there, but no other word can look at it."""
import os, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
MODEL = os.environ.get("MODEL", "Qwen/Qwen3-0.6B"); torch.set_num_threads(int(os.environ.get("THREADS", 4)))
tk = AutoTokenizer.from_pretrained(MODEL); tk.padding_side = "right"
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, attn_implementation="eager").eval()
def tokens(text):
    e = tk(text, return_offsets_mapping=True); return e["input_ids"], e["offset_mapping"]
def span(text, word, nth=0):
    """The tokens that make up a word of the sentence."""
    i = -1
    for _ in range(nth + 1): i = text.index(word, i + 1)
    return [t for t, (a, b) in enumerate(tokens(text)[1]) if a < i + len(word) and b > i]
@torch.no_grad()
def read(text, covers=((),), attention=False):
    """Reads one sentence once per cover (a list of token positions). Returns states [cover, step, token, numbers], guesses [cover, token, vocabulary], attention."""
    ids, _ = tokens(text); n = len(ids); mask = torch.full((len(covers), 1, n, n), torch.finfo(torch.float32).min).triu(1)
    for c, cover in enumerate(covers):
        for t in cover: mask[c, 0, t + 1:, t] = torch.finfo(torch.float32).min
    r = model(input_ids=torch.tensor([ids] * len(covers)), attention_mask=mask, output_hidden_states=True, output_attentions=attention)
    return torch.stack(r.hidden_states, 1), r.logits, (torch.stack(r.attentions, 1) if attention else None)

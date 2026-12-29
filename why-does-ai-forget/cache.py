# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers"]
# ///
"""What the KV cache saves: a conversation of 4,000 tokens, of which only the last 200 are new. Read once from the start and once with the stored keys and values of the first 3,800.
Both ways then answer the same question; the script compares time and answer. Usage: cache.py small|large de|en"""
import json, os, statistics, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from talk import ASK, NAMES, messages
torch.set_num_threads(int(os.environ.get("THREADS", 4))); RUNS, TOTAL, NEW, ANSWER = 3, 4000, 200, 12
size, lang = sys.argv[1:3]; N = NAMES[size]; tk = AutoTokenizer.from_pretrained(N)
m = AutoModelForCausalLM.from_pretrained(N, dtype=torch.bfloat16 if size == "large" else torch.float32).eval(); M = messages(lang)
text = lambda msgs, **k: tk(tk.apply_chat_template(msgs, tokenize=False, enable_thinking=False, **k))["input_ids"]
# The greeting stays at the start, the talk about cooking repeats until the text is long enough; the question comes last.
end = text([{"role": "user", "content": ASK[lang]}], add_generation_prompt=True); talk = text(M[:2] + M[2:] * 60)[: TOTAL - len(end)]; ids = torch.tensor([talk + end]); assert ids.shape[1] == TOTAL
def read(new, cache=None):
    t = time.perf_counter(); r = m(new, cache=cache, use_cache=True, logits_to_keep=1); return time.perf_counter() - t, r
def answer(r):
    out, r1 = [], r
    for _ in range(ANSWER):
        out.append(int(r1.logits[0, -1].argmax()))
        if out[-1] == tk.eos_token_id: break
        r1 = m(torch.tensor([[out[-1]]]), cache=r1.past_key_values, use_cache=True)
    return tk.decode(out, skip_special_tokens=True).strip()
fresh, stored, answers = [], [], set()
with torch.no_grad():
    m(ids[:, :50])
    for i in range(RUNS):
        s, r = read(ids); fresh.append(s); a = answer(r); del r
        _, old = read(ids[:, :-NEW]); mb = sum(x.nbytes for l in old.past_key_values.layers for x in (l.keys, l.values)) / 1e6
        s, r = read(ids[:, -NEW:], old.past_key_values); stored.append(s); b = answer(r); answers.add((a, b)); del r, old
        print(f"{size} {lang} run {i+1}: all {TOTAL} tokens {fresh[-1]:.1f}s, only the {NEW} new ones {stored[-1]:.2f}s, stored {mb:.0f} MB, answers {a!r} / {b!r}", flush=True)
out = {"tokens": TOTAL, "new": NEW, "seconds from the start": fresh, "seconds with the cache": stored, "times faster": statistics.median(fresh) / statistics.median(stored), "cache in MB": mb, "answers (from the start, with the cache)": sorted(answers)}
json.dump(out, open(f"cache_{size}_{lang}.json", "w"), ensure_ascii=False, indent=1); print(f"{out['times faster']:.1f} times faster")

# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers"]
# ///
"""A conversation grows and the window stays the same size. After every exchange the model is asked for the name it was told at the start: the likeliest answer and some drawn ones.
What no longer fits is left out, the oldest exchange first. Usage: window.py small|large de|en [tokens in the window]"""
import json, os, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from talk import ASK, NAMES, messages
torch.set_num_threads(int(os.environ.get("THREADS", 4))); torch.manual_seed(7); DRAWS = int(os.environ.get("DRAWS", 20))
size, lang = sys.argv[1:3]; WINDOW = int(sys.argv[3]) if sys.argv[3:] else 150; N = NAMES[size]; tk = AutoTokenizer.from_pretrained(N)
m = AutoModelForCausalLM.from_pretrained(N, dtype=torch.bfloat16 if size == "large" else torch.float32).eval(); M = messages(lang); out = {"window": WINDOW, "states": []}
def prompt(first, last): return tk(tk.apply_chat_template(M[first:last] + [{"role": "user", "content": ASK[lang]}], tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt")
for last in range(2, len(M) + 1, 2):
    whole = prompt(0, last)["input_ids"].shape[1]; first = next(f for f in range(0, last, 2) if prompt(f, last)["input_ids"].shape[1] <= WINDOW)
    t = time.time(); e = prompt(first, last); n = e["input_ids"].shape[1]; say = lambda r: [tk.decode(x[n:], skip_special_tokens=True).strip() for x in r]
    with torch.no_grad():
        top = say(m.generate(**e, max_new_tokens=12, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tk.eos_token_id))[0]
        drawn = say(m.generate(**e, max_new_tokens=12, do_sample=True, temperature=.7, top_p=.8, top_k=20, num_return_sequences=DRAWS, pad_token_id=tk.eos_token_id)) if DRAWS else []
    out["states"].append({"messages": last, "first in the window": first, "whole": whole, "in the window": n, "likeliest": top, "drawn": drawn})
    print(f"{size} {lang} after {last:2} messages: {whole:3} tokens, keeps {first + 1}-{last} ({n:3})  {time.time()-t:3.0f}s  Marlene {sum('Marlene' in d for d in drawn)}/{DRAWS}  {top!r}", flush=True)
    json.dump(out, open(f"window_{size}_{lang}.json", "w"), ensure_ascii=False, indent=1)

# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers"]
# ///
"""Gives the same questions to a language model before and after its second phase of learning. No dice: always the likeliest next token. Usage: chat.py base | chat"""
import json, os, sys, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
ASK = {"de": ["Wie koche ich Reis?", "Was soll ich meiner Mutter zum Geburtstag schenken?", "Warum ist der Himmel blau?", "Kannst du mir beim Umzug helfen?", "Wie lange muss ein Ei kochen?", "Schreibe eine Einladung zum Sommerfest."],
       "en": ["How do I cook rice?", "What should I give my mother for her birthday?", "Why is the sky blue?", "Can you help me move house?", "How long should I boil an egg?", "Write an invitation to our summer party."]}
kind = sys.argv[1]; name = {"base": "Qwen/Qwen3-0.6B-Base", "chat": "Qwen/Qwen3-0.6B"}[kind]
tk = AutoTokenizer.from_pretrained(name); m = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32).eval(); out = {}
for lang, Q in ASK.items():
    for q in Q:
        text = q if kind == "base" else tk.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        e = tk(text, return_tensors="pt")
        with torch.no_grad(): r = m.generate(**e, max_new_tokens=40, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tk.eos_token_id)
        out[q] = tk.decode(r[0, e["input_ids"].shape[1]:], skip_special_tokens=True); print(f"[{kind}] {q}\n   -> {out[q]!r}", flush=True)
json.dump(out, open(f"chat_{kind}.json", "w"), ensure_ascii=False, indent=1)

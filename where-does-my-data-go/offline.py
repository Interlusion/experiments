# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers","accelerate"]
# ///
"""Asks an open model on this computer for something private, with no network at all. Load the model once, then start this in a container without a network (docker run --network none) or pull the plug. Usage: HF_HUB_OFFLINE=1 python offline.py de"""
import json, socket, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
lang = sys.argv[1]; NAME = "Qwen/Qwen3-1.7B"
ASK = {"de": "Schreib eine kurze, freundliche Mail an meinen Chef Herrn Brandt: Ich habe seit gestern Fieber und komme heute nicht zur Arbeit.", "en": "Write a short, friendly email to my boss, Mr Brandt: I have had a fever since yesterday and I am not coming to work today."}[lang]
def network():
    try: socket.create_connection(("interlusion.dev", 443), timeout=5).close(); return True
    except OSError: return False
reached = network(); print("network:", reached, flush=True)
torch.manual_seed(1); tk = AutoTokenizer.from_pretrained(NAME); m = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32).eval()
x = tk(tk.apply_chat_template([{"role": "user", "content": ASK}], tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt")
t = time.time(); runs = []
for _ in range(3):
    with torch.no_grad(): y = m.generate(**x, max_new_tokens=250, do_sample=True, temperature=0.7, top_p=0.8, top_k=20)
    runs.append(tk.decode(y[0, x["input_ids"].shape[1]:], skip_special_tokens=True)); print("---\n" + runs[-1], flush=True)
print(f"{time.time() - t:.0f}s"); json.dump({"model": NAME, "network": reached, "ask": ASK, "seconds": round(time.time() - t), "answers": runs}, open(f"offline_{lang}.json", "w"), ensure_ascii=False, indent=1)

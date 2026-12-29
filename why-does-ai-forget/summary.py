# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers"]
# ///
"""What survives when a language model sums up the conversation so that it fits in again: 20 summaries, and how many still have each detail.
Usage: summary.py small|large de|en"""
import json, os, re, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from talk import NAMES, messages
torch.set_num_threads(int(os.environ.get("THREADS", 4))); torch.manual_seed(7); DRAWS = int(os.environ.get("DRAWS", 20))
ASK = {"de": "Fasse unser Gespräch in höchstens 40 Wörtern zusammen, damit wir in einem neuen Chat weitermachen können.", "en": "Sum up our conversation in at most 40 words, so that we can carry on in a new chat."}
DETAILS = {"de": {"name": "marlene", "guests": "gäste|vier|personen", "soup": "suppe", "25 minutes": "25", "bread": "brot", "freezer": "frier|froren|monat"},
           "en": {"name": "marlene", "guests": "guest|four|people", "soup": "soup", "25 minutes": "25", "bread": "bread", "freezer": "freez|froz|month"}}
NUTS = {"de": r"\b\w*(nuss|nüsse)\w*", "en": r"\bnuts?\b"}
NOT = r"kein|nicht|ohne|weg|\bno\b|n't|not\b|without|allerg|avoid|free|leave out|unverträg"
def nuts(text, lang):
    """Whether a summary still says that she can't eat nuts, says the opposite, or doesn't mention it."""
    about = [x for x in re.split(r"(?<=[.!?])\s+|\n", text) if re.search(NUTS[lang], x, re.I)]
    return "missing" if not about else "right" if any(re.search(NOT, x, re.I) for x in about) else "reversed"
def count(texts, lang): return {k: sum(bool(re.search(w, x, re.I)) for x in texts) for k, w in DETAILS[lang].items()} | {f"nuts {k}": sum(nuts(x, lang) == k for x in texts) for k in ("right", "reversed", "missing")}
size, lang = sys.argv[1:3]; N = NAMES[size]; tk = AutoTokenizer.from_pretrained(N); m = AutoModelForCausalLM.from_pretrained(N, dtype=torch.bfloat16 if size == "large" else torch.float32).eval()
e = tk(tk.apply_chat_template(messages(lang) + [{"role": "user", "content": ASK[lang]}], tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt"); n = e["input_ids"].shape[1]; t = time.time(); texts = []
while len(texts) < DRAWS:
    with torch.no_grad(): r = m.generate(**e, max_new_tokens=110, do_sample=True, temperature=.7, top_p=.8, top_k=20, num_return_sequences=min(10, DRAWS - len(texts)), pad_token_id=tk.eos_token_id)
    texts += [tk.decode(x[n:], skip_special_tokens=True).strip() for x in r]
kept = count(texts, lang)
json.dump({"question": ASK[lang], "kept": kept, "summaries": texts}, open(f"summary_{size}_{lang}.json", "w"), ensure_ascii=False, indent=1)
print(f"{size} {lang} {time.time()-t:.0f}s of {DRAWS}: {kept}"); [print("   ", x.replace("\n", " / ")[:330]) for x in texts[:3]]

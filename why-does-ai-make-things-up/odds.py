# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers"]
# ///
"""How a language model spreads its 100 per cent over all years, without any draw: the chance of every year from 1000 to 2029 after "… was born in ".
Usage: odds.py small|large [de|en [person …]]"""
import json, os, sys, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
from people import ASK, NAMES, PEOPLE, SHORT
START = {"de": "{} wurde im Jahr ", "en": "{} was born in "}
size = sys.argv[1]; tk = AutoTokenizer.from_pretrained(NAMES[size]); m = AutoModelForCausalLM.from_pretrained(NAMES[size], dtype=torch.bfloat16 if size == "large" else torch.float32).eval()
digits = [tk.encode(str(d))[0] for d in range(10)]; assert all(len(tk.encode(str(y))) == 4 for y in (1000, 1879, 2024))

def chances(prompt):
    """The chance of each year, digit by digit (the model reads every digit as a token of its own). Beginnings below 1 in 10,000 are left out."""
    base = tk(prompt)["input_ids"]; at = {"": 1.0}
    for _ in range(4):
        keys = [k for k in at if at[k] > 1e-4 and (not k or k[0] == "1" or k[:3] in ("2", "20", "200", "201", "202"))]; new = {}
        for i in range(0, len(keys), 25):
            part = keys[i:i + 25]; x = torch.tensor([base + [digits[int(c)] for c in k] for k in part])
            with torch.no_grad(): p = m(x, logits_to_keep=1).logits[:, -1].float().softmax(-1)
            for k, row in zip(part, p): new |= {k + str(d): at[k] * row[digits[d]].item() for d in range(10)}
        at = new
    return {int(k): v for k, v in at.items()}

out = {}
for lang, people in PEOPLE.items():
    if sys.argv[2:] and lang not in sys.argv[2:]: continue
    for key, name in people.items():
        if sys.argv[3:] and key not in sys.argv[3:]: continue
        prompt = tk.apply_chat_template([{"role": "user", "content": ASK[lang].format(name) + SHORT[lang]}], tokenize=False, add_generation_prompt=True, enable_thinking=False) + START[lang].format(name[0].upper() + name[1:])
        c = chances(prompt); total = sum(c.values()); best = sorted(c.items(), key=lambda x: -x[1])[:8]
        out[f"{lang} {key}"] = {"any year": round(total, 4), "best": {y: round(v / total, 4) for y, v in best}, "years above 1%": sum(v / total > .01 for v in c.values())}
        print(f"{size} {lang} {key:9} any year {total:.0%}  years above 1%: {out[f'{lang} {key}']['years above 1%']:3}  " + ", ".join(f"{y} {v/total:.0%}" for y, v in best[:5]), flush=True)
name = f"odds_{size}.json"
if os.path.exists(name): out = json.load(open(name)) | out
json.dump(out, open(name, "w"), ensure_ascii=False, indent=1)

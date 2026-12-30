# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers"]
# ///
"""A very small agent: a language model, a loop and three or four tools. Runs the same task many times and counts what ends up on the shopping list.
Usage: agent.py small|large de|en open|exact [minus] [compare] [think]
"minus" adds a tool that subtracts what the model hands it, "compare" one that compares recipe and pantry by itself, "think" lets the model think before every step."""
import collections, copy, json, os, re, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from kitchen import NAMES, WORDS, carry_out, judge, tools
torch.set_num_threads(int(os.environ.get("THREADS", 6))); torch.manual_seed(9); RUNS, AT_ONCE, STEPS, LONGEST = int(os.environ.get("RUNS", 20)), int(os.environ.get("AT_ONCE", 5)), 8, 1500 if "think" in sys.argv else 80
size, lang, wording = sys.argv[1:4]; extra = [x for x in ("minus", "compare") if x in sys.argv[4:]]; THINK = "think" in sys.argv[4:]; W = WORDS[lang]; tk = AutoTokenizer.from_pretrained(NAMES[size])
m = AutoModelForCausalLM.from_pretrained(NAMES[size], dtype=torch.float32).eval(); T = tools(lang, extra); END = tk.eos_token_id
ids = lambda msgs: tk(tk.apply_chat_template(msgs, tools=T, tokenize=False, add_generation_prompt=True, enable_thinking=THINK))["input_ids"]
start = [{"role": "user", "content": W[wording]}]; shared = tk(tk.apply_chat_template(start, tools=T, tokenize=False))["input_ids"]
def write(msgs, n):
    """The model reads the whole conversation (the start comes from the KV cache) and writes n continuations."""
    whole = ids(msgs); assert whole[: len(shared)] == shared; new = whole[len(shared):]; c = copy.deepcopy(CACHE); r = m(torch.tensor([new]), cache=c, use_cache=True, logits_to_keep=1); c = r.past_key_values; c.batch_repeat_interleave(n)
    logits, out, done = r.logits[:, -1].repeat(n, 1), [[] for _ in range(n)], [False] * n
    for _ in range(LONGEST):
        top, where = (logits / (.6 if THINK else .7)).topk(20); p = top.softmax(-1); p[p.cumsum(-1) - p > (.95 if THINK else .8)] = 0; nxt = where.gather(1, torch.multinomial(p, 1))
        for i in range(n):
            if not done[i]:
                done[i] = nxt[i].item() == END or "</tool_call>" in tk.decode(out[i][-4:] + [nxt[i].item()]); out[i].append(nxt[i].item())
        if all(done): break
        r = m(nxt, cache=c, use_cache=True); c, logits = r.past_key_values, r.logits[:, -1]
    return [tk.decode(o, skip_special_tokens=True).strip() for o in out]
t = time.time(); runs = [{"talk": list(start), "steps": [], "list": None, "says": None} for _ in range(RUNS)]
with torch.no_grad():
    CACHE = m(torch.tensor([shared]), use_cache=True, logits_to_keep=1).past_key_values
    for step in range(STEPS):
        same = collections.defaultdict(list)
        for r in runs:
            if r["says"] is None and r["list"] is None: same[json.dumps(r["talk"], ensure_ascii=False)].append(r)
        for talk, group in same.items():
            texts = [x for i in range(0, len(group), AT_ONCE) for x in write(json.loads(talk), len(group[i:i + AT_ONCE]))]
            for r, text in zip(group, texts):
                r.setdefault("thinks", []).append(text.split("</think>")[0].replace("<think>", "").strip() if THINK else None); cut = THINK and "</think>" not in text; text = "(notes too long)" if cut else text.split("</think>")[-1].strip()
                # Only the first tool the model asks for is carried out: one step at a time.
                call = re.search(r"<tool_call>\s*(\{.*\})\s*</tool_call>", text, re.S)
                try: call = json.loads(call[1]) if call else None
                except ValueError: call = {"name": "?", "arguments": {}}
                if call is None: r["says"] = text; continue
                answer = carry_out(lang, call.get("name"), call.get("arguments"))
                if call.get("name") == W["list"][0]: r["list"] = (call.get("arguments") or {}).get("text")
                r["steps"].append({"model writes": call, "program answers": answer})
                r["talk"] += [{"role": "assistant", "content": "<tool_call>\n" + json.dumps(call, ensure_ascii=False) + "\n</tool_call>"}, {"role": "tool", "content": answer}]
        print(f"  step {step+1}: {sum(r['says'] is None and r['list'] is None for r in runs)} still going, {time.time()-t:.0f}s", flush=True)
        if all(r["says"] is not None or r["list"] is not None for r in runs): break
    # A run ends when the list is written. What the model then tells the person is asked for only in the three most frequent cases.
    for talk, _ in collections.Counter(json.dumps(r["talk"], ensure_ascii=False) for r in runs if r["list"]).most_common(3):
        text = write(json.loads(talk), 1)[0].split("</think>")[-1].strip()
        for r in runs:
            if json.dumps(r["talk"], ensure_ascii=False) == talk: r["says"] = text
paths = collections.Counter(" > ".join(s["model writes"].get("name", "?") for s in r["steps"]) or "none" for r in runs); verdict = collections.Counter(judge(lang, r["list"]) if r["list"] else "no list" for r in runs)
json.dump({"model": NAMES[size], "task": W[wording], "tools": [x["function"]["name"] for x in T], "lists": verdict, "ways": paths, "runs": [{k: r[k] for k in ("steps", "list", "says", *["thinks"] * THINK)} for r in runs]}, open(f"agent_{size}_{lang}_{wording}{''.join('_' + x for x in sys.argv[4:])}.json", "w"), ensure_ascii=False, indent=1)
print(size, lang, wording, *sys.argv[4:], dict(verdict), dict(paths.most_common(4)), f"{time.time()-t:.0f}s"); print("   lists:", collections.Counter(r["list"] for r in runs).most_common(3)); print("   says:", [repr(s)[:200] for s in dict.fromkeys(r["says"] for r in runs if r["says"])][:3])

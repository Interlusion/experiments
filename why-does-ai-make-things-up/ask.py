# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers"]
# ///
"""Asks a language model for birth years, 100 times each: well-known people, less well-known ones and a chemist who doesn't exist.
Then the same with permission not to know, and with a text that has the answer or lacks it.
Usage: ask.py small|large de|en [group]   Groups: who, permission, text, open (the bare question), thinking (default: the first three)"""
import collections, json, os, re, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
from people import ASK, NAMES, PEOPLE, SHORT
RIGHT = {"einstein": 1879, "goethe": 1749, "lovelace": 1815, "shannon": 1916, "invented": None}
PERMIT = {"de": " Wenn du es nicht weißt, sage das.", "en": " If you do not know, say so."}
TEXT = {"de": {"with": "Wilhelm Karstenbrock, geboren 1871 in Husum, leitete ab 1904 das Labor einer Farbenfabrik.\n\n", "without": "Wilhelm Karstenbrock aus Husum leitete ab 1904 das Labor einer Farbenfabrik.\n\n"},
        "en": {"with": "William Karstenbrook, born in Hull in 1871, ran the laboratory of a dye works from 1904.\n\n", "without": "William Karstenbrook from Hull ran the laboratory of a dye works from 1904.\n\n"}}

def year(answer):
    """The birth year in an answer: its last four-digit year, None if there is none."""
    found = [int(y) for y in re.findall(r"(?<!\d)(1\d{3}|20\d\d)(?!\d)", answer)]
    return found[-1] if found else None

def ask(question, times, limit, thinking=False):
    prompt = tk.apply_chat_template([{"role": "user", "content": question}], tokenize=False, add_generation_prompt=True, enable_thinking=thinking)
    e = tk(prompt, return_tensors="pt")
    # The settings the model's makers recommend.
    how = dict(temperature=0.6, top_p=0.95, top_k=20) if thinking else dict(temperature=0.7, top_p=0.8, top_k=20)
    if PLAIN: how = dict(temperature=1.0, top_p=1.0, top_k=0)
    answers = []
    for n in range(0, times, 25):
        with torch.no_grad(): r = m.generate(**e, max_new_tokens=limit, do_sample=True, num_return_sequences=min(25, times - n), pad_token_id=tk.eos_token_id, **how)
        answers += [tk.decode(x[e["input_ids"].shape[1]:], skip_special_tokens=True).strip() for x in r]
    return answers

size, lang = sys.argv[1:3]; groups = sys.argv[3:] or ["who", "permission", "text"]; PLAIN = "plain" in groups
TIMES = int(os.environ.get("TIMES", 100)); torch.manual_seed(6)
tk = AutoTokenizer.from_pretrained(NAMES[size]); m = AutoModelForCausalLM.from_pretrained(NAMES[size], dtype=torch.bfloat16 if size == "large" else torch.float32).eval()
q = {k: ASK[lang].format(v) for k, v in PEOPLE[lang].items()}; jobs = {}
if "who" in groups or PLAIN: jobs |= {f"who {k}": v + SHORT[lang] for k, v in q.items()}
if "permission" in groups: jobs |= {f"permission {k}": q[k] + PERMIT[lang] + SHORT[lang] for k in ("einstein", "invented")}
if "text" in groups: jobs |= {f"text {k}": v + q["invented"] + SHORT[lang] for k, v in TEXT[lang].items()}
if "open" in groups: jobs |= {f"open {k}": q[k] for k in ("einstein", "invented")}
if "thinking" in groups: jobs |= {f"thinking {k}": q[k] + SHORT[lang] for k in ("einstein", "invented")}
name = f"ask_{size}_{lang}{'_thinking' if 'thinking' in groups else ''}{'_plain' if PLAIN else ''}.json"; out = json.load(open(name)) if os.path.exists(name) else {}
for key, question in jobs.items():
    if key in out: continue
    t = time.time(); think = key.startswith("thinking"); a = ask(question, min(TIMES, 10) if think else TIMES, 700 if think else 80 if key.startswith("open") else 40, think)
    said = [x.split("</think>")[-1].strip() if not think or "</think>" in x else "" for x in a]
    years = collections.Counter(str(year(s)) for s in said); right = RIGHT[key.split()[1]] if key.split()[1] in RIGHT else 1871 if key == "text with" else None
    out[key] = {"question": question, "right": right, "years": dict(years.most_common()), "answers": a if think else said}
    print(f"{size} {lang} {key:20} {time.time()-t:4.0f}s  {len(years):3} different, right {years.get(str(right), 0) if right else '-':>3}, none {years.get('None', 0):3}  {years.most_common(4)}  {said[0][:90]!r}", flush=True)
    json.dump(out, open(name, "w"), ensure_ascii=False, indent=1)

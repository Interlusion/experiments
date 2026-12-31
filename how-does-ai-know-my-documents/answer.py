# /// script
# requires-python = ">=3.12"
# dependencies = ["torch", "transformers"]
# ///
"""Asks a small language model the questions: without the house rules ("alone"), with the three rules the search found ("three"), with the same three and leave to say that the answer isn't there ("leave"), with all twelve ("all"), or with the first two it found and an outdated version of the first one below it ("old") or above it ("older").
Usage: answer.py de|en alone|three|leave|all|old|older TRIES [question number ...]"""
import collections, json, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from rules import passages
torch.set_num_threads(6); torch.manual_seed(8); lang, how, tries = sys.argv[1], sys.argv[2], int(sys.argv[3]); NAME = "Qwen/Qwen3-1.7B"; AT_ONCE = 20
found = json.load(open(f"found_{lang}.json"))["questions"]; which = [int(x) for x in sys.argv[4:]] or [i for i, x in enumerate(found, 1) if not x["added"]]; DOC = passages(lang)
W = {"de": {"rules": "Aus der Hausordnung:", "ask": "Frage: {}", "alone": "{} Antworte in einem Satz.", "three": "Beantworte die Frage in einem Satz und nur nach der Hausordnung.", "leave": "Beantworte die Frage in einem Satz und nur nach der Hausordnung. Steht die Antwort dort nicht, sag das."},
     "en": {"rules": "From the house rules:", "ask": "Question: {}", "alone": "{} Answer in one sentence.", "three": "Answer the question in one sentence and only from the house rules.", "leave": "Answer the question in one sentence and only from the house rules. If the answer isn't there, say so."}}[lang]
OLD = {"de": ("von 9 bis 12 Uhr", "von 8 bis 18 Uhr"), "en": ("from 9 am to noon", "from 8 am to 6 pm")}[lang]
def prompt(x):
    if how in ("old", "older"): a, b = (DOC[i - 1] for i in x["order"][:2]); assert OLD[0] in a; both = [a, a.replace(*OLD)][:: 1 if how == "old" else -1]; return "\n".join([W["rules"], *both, b, "", W["ask"].format(x["question"]), W["three"]])
    if how == "alone": return W["alone"].format(x["question"])
    return "\n".join([W["rules"], *(DOC[i - 1] for i in (sorted(x["order"]) if how == "all" else x["order"][:3])), "", W["ask"].format(x["question"]), W["leave" if how == "leave" else "three"]])
tk = AutoTokenizer.from_pretrained(NAME, padding_side="left"); m = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32).eval(); t = time.time()
jobs = [i for i in which for _ in range(tries)]; said = collections.defaultdict(list)
for k in range(0, len(jobs), AT_ONCE):
    part = jobs[k:k + AT_ONCE]; x = tk([tk.apply_chat_template([{"role": "user", "content": prompt(found[i - 1])}], tokenize=False, add_generation_prompt=True, enable_thinking=False) for i in part], return_tensors="pt", padding=True)
    with torch.no_grad(): y = m.generate(**x, max_new_tokens=80, do_sample=True, temperature=.7, top_p=.8, top_k=20)
    for i, r in zip(part, y): said[i].append(tk.decode(r[x["input_ids"].shape[1]:], skip_special_tokens=True).strip().replace("\n", " "))
json.dump({"model": NAME, "how": how, "example": prompt(found[which[0] - 1]), "answers": [{"number": i, "question": found[i - 1]["question"], "says": said[i]} for i in which]}, open(f"said_{lang}_{how}_{tries}.json", "w"), ensure_ascii=False, indent=1)
for i in which:
    x = found[i - 1]; print(f"{i:2} §{x['answered by'] or '–'} {x['question']}  {[*x['order'][:3]]}"); [print(f"     {n}x {s[:210]}") for s, n in collections.Counter(said[i]).most_common()]
print(f"{time.time() - t:.0f}s")

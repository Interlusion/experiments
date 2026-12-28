# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers","numpy"]
# ///
"""What the model takes for the next word: whole words, put together from their pieces, with their probabilities."""
import json, sys, torch
from model import model, read, tk
def words(text, top=6, least=0.003):
    done, todo = {}, [("", 1.0)]
    while todo:
        w, p = todo.pop(); q = read(text + w)[1][0, -1].softmax(-1); v, i = q.topk(60); go = 0
        for x, t in zip(v.tolist(), i.tolist()):
            t = tk.decode(t)
            if w and not t[:1].isalpha(): continue
            if not w and not t.startswith(" "): continue
            go += x
            if p * x >= least: todo.append((w + t, p * x))
        if w: done[w.strip()] = done.get(w.strip(), 0) + p * max(0.0, 1 - go)
    return sorted(done.items(), key=lambda k: -k[1])[:top]
if __name__ == "__main__":
    print("the table at the entrance is also the table at the exit:", bool(model.config.tie_word_embeddings), "| steps", model.config.num_hidden_layers, "| numbers per word", model.config.hidden_size, "| heads", model.config.num_attention_heads)
    S = {"de": ["Er setzte sich im Park auf die Bank und", "Er überfiel die Bank und", "Er brachte sein Geld zur Bank und", "Er ging mit seinem Geld zur Bank und", "Er zählte im Park sein Geld auf der Bank und"],
         "en": ["They sat by the river on the bank and", "She took her money to the bank and", "She walked along the river with her money to the bank and", "He robbed the bank and"]}
    out = {l: {s: [[w, round(100 * p, 1)] for w, p in words(s)] for s in S[l]} for l in sys.argv[1:]}
    for l in out:
        for s, r in out[l].items(): print(s, "->", r)
    json.dump(out, open("guess.json", "w"), ensure_ascii=False, indent=1)

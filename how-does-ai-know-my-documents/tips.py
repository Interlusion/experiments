# /// script
# requires-python = ">=3.12"
# dependencies = ["torch", "transformers"]
# ///
"""Checks the post's tips against the search: asking in the document's own words, an outdated version in the same folder, and questions about the whole document. At the end, how near single words lie to the sofa.
Usage: tips.py de|en"""
import json, sys, torch, torch.nn.functional as F
from transformers import AutoModel, AutoTokenizer
from rules import passages
torch.set_num_threads(4); lang = sys.argv[1]; NAME = "Qwen/Qwen3-Embedding-0.6B"; DOC = passages(lang); TASK = "Given a question from a tenant, retrieve the paragraph of the house rules that answers it"
OLD = {"de": "§ 2 Lärmende Arbeiten: Arbeiten mit Hammer und Maschinen sind montags bis samstags von 8 bis 18 Uhr erlaubt.", "en": "§ 2 Noisy work: Work with hammers and machines is allowed from 8 am to 6 pm, Monday to Saturday."}[lang]
ASK = {"de": ["Wohin mit dem alten Sofa?", "Wohin mit dem Sperrmüll?", "Wohin mit meinem alten Sofa, ist das Sperrmüll?", "Wie entsorge ich mein altes Sofa?", "Wohin mit alten Möbeln?", "Wohin mit dem alten Kühlschrank?", "Wohin mit der alten Matratze?", "Darf ich sonntags Staub saugen?", "Gilt sonntags Ruhe?", "Bis wie viel Uhr darf ich samstags bohren?", "Was ist in diesem Haus alles verboten?", "Fasse die Hausordnung zusammen.", "Wie viele Paragrafen hat die Hausordnung?"],
       "en": ["How do I get rid of my old sofa?", "Where do bulky items go?", "Where does the old furniture go?", "How do I get rid of my old fridge?", "Can I vacuum on Sundays?", "Do we have quiet hours on Sundays?", "How late can I drill on a Saturday?", "What is forbidden in this building?", "Summarise the house rules.", "How many paragraphs do the house rules have?"]}[lang]
tk = AutoTokenizer.from_pretrained(NAME, padding_side="left"); m = AutoModel.from_pretrained(NAME, dtype=torch.float32).eval()
@torch.no_grad()
def place(texts):
    x = tk(texts, padding=True, return_tensors="pt"); return F.normalize(m(**x).last_hidden_state[:, -1], dim=-1)
near = place([f"Instruct: {TASK}\nQuery:{a}" for a in ASK]) @ place([*DOC, OLD]).T; names = [*(f"§{i}" for i in range(1, len(DOC) + 1)), "§2 old"]
for a, s in zip(ASK, near.tolist()): print(f"{a:50}", *(f"{names[i]} {s[i]:.2f}" for i in sorted(range(len(names)), key=lambda i: -s[i])[:5]), "| §8 on place", 1 + sorted(range(len(DOC)), key=lambda i: -s[i]).index(7))
WORDS = {"de": ["Sofa", "Möbel", "Fahrrad", "Sperrmüll", "Treppenhaus", "Balkon", "Abfall"], "en": ["sofa", "furniture", "bicycle", "bulky items", "stairwell", "balcony", "waste"]}[lang]; w = place(WORDS)
print(WORDS[0], *(f"{b} {float(w[0] @ w[i]):.2f}" for i, b in enumerate(WORDS) if i))

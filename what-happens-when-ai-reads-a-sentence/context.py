# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers","numpy"]
# ///
"""Puts one sentence in front of the undecided one and measures where "Bank"/"bank" ends up now. Same scale as cover.py: -1 the one to sit on (English: the riverside), +1 the one with the money."""
import json, sys, torch
from model import read, span
from sentences import WORD
SENTENCE = {"de": "Er zählte im Park sein Geld auf der Bank", "en": "She walked along the river with her money to the bank"}
LEAD = {"de": {"bench": ["Er war müde und wollte sich setzen.", "Er suchte einen Platz in der Sonne.", "Seine Beine taten ihm weh.", "Neben ihm saß eine alte Frau und fütterte die Tauben.", "Er setzte sich hin und holte seine Geldbörse heraus."],
               "money": ["Er wollte wissen, ob er sich ein Auto leisten kann.", "Er hatte lange gespart.", "Die Zinsen waren gestiegen.", "Er öffnete die App und sah sich seinen Kontostand an.", "Er überlegte, ob er einen Kredit braucht."],
               "neither": ["Es war Dienstag.", "Er hieß Peter."]},
        "en": {"bench": ["She wanted to watch the ducks.", "She was looking for a place to fish.", "It was warm and she wanted to sit in the grass.", "Her boat was waiting for her.", "She wanted to dip her feet in the water."],
               "money": ["She wanted to open an account.", "She had been paid that morning.", "She wanted to get there before it closed.", "She was worried about her loan.", "She had saved for years."],
               "neither": ["It was a Tuesday.", "Her name was Anna."]}}
def main(lang):
    w = WORD[lang]; G = json.load(open(f"bank_{lang}.json")); last = lambda s: read(s)[0][0, 28, span(s, w)[-1]]
    a, b = [torch.stack([last(s) for s in g]).mean(0) for g in G]; mid, d = (a + b) / 2, b - a
    score = lambda s: round(float(((last(s) - mid) * d).sum() / (d * d).sum() * 2), 2)
    r = {"alone": score(SENTENCE[lang]), **{k: {l: score(f"{l} {SENTENCE[lang]}") for l in v} for k, v in LEAD[lang].items()}}
    json.dump(r, open(f"context_{lang}.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(r, ensure_ascii=False, indent=1))
if __name__ == "__main__": main(sys.argv[1])

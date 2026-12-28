# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy","scipy","scikit-learn"]
# ///
"""How often a word has a given neighbour, per 1,000 times it is written. All forms of the neighbour count."""
import json, sys
from count import load
FORMS = {"en": {"bark": "bark barks barked barking", "scratch": "scratch scratches scratched scratching", "feed": "feed feeds fed feeding", "tail": "tail tails",
  "drive": "drive drives drove driven driving", "park": "park parks parked parking", "eat": "eat eats ate eaten eating", "drink": "drink drinks drank drunk drinking",
  "play": "play plays played playing", "wear": "wear wears wore worn wearing"},
 "de": {"bellen": "bellen bellt bellte bellten gebellt bellend bellende bellenden", "kratzen": "kratzen kratzt kratzte gekratzt zerkratzt", "füttern": "füttern füttere fütterst füttert fütterte fütterten gefüttert", "schwanz": "schwanz schwänze",
  "fahren": "fahren fahre fährst fährt fahrt fuhr fuhren gefahren", "parken": "parken parke parkt parkte geparkt parkst einparken", "fressen": "fressen fresse frisst frißt fraß fraßen gefressen friss", "essen": "essen esse isst ißt esst aß aßen gegessen iss", "trinken": "trinken trinke trinkst trinkt trank tranken getrunken trink",
  "spielen": "spielen spiele spielst spielt spielte spielten gespielt", "tragen": "tragen trage trägst trägt trug trugen getragen"}}
WORDS = {"en": "dog cat horse car truck bus bread cheese apple wine beer tea piano guitar violin shirt hat coat".split(),
 "de": "hund katze pferd auto lastwagen bus brot käse apfel wein bier tee klavier gitarre geige hemd hut mantel".split()}
lang = sys.argv[1]; vocab, n, table, _ = load(lang); ix = {w: i for i, w in enumerate(vocab)}
out = {w: {k: round(float(sum(table[ix[w], ix[f]] for f in forms.split() if f in ix)) / n[w] * 1000, 1) for k, forms in FORMS[lang].items()} for w in WORDS[lang]}
print("\t".join(["", *FORMS[lang]])); [print("\t".join([w, *(f"{v:g}" for v in r.values())])) for w, r in out.items()]
json.dump(out, open(f"neighbours_{lang}.json", "w"), ensure_ascii=False, indent=1)

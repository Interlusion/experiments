"""The task, the tools and the program that carries them out. The model never touches the kitchen: it writes the name of a tool, and the code below does the rest."""
import re
NAMES = {"small": "Qwen/Qwen3-0.6B", "large": "Qwen/Qwen3-1.7B"}
WORDS = {
    "de": {
        "open": "Ich koche heute Kartoffelsuppe für vier Personen. Schreib auf den Einkaufszettel, was mir dafür noch fehlt.",
        "exact": "Ich koche heute Kartoffelsuppe für vier Personen. Sieh im Rezept nach, was ich brauche, und im Vorrat, was ich habe. Schreib dann auf den Einkaufszettel, was noch fehlt.",
        "recipe": ("rezept", "Schlägt ein Rezept nach und nennt die Zutaten.", {"gericht": "Name des Gerichts"}, "800 g Kartoffeln, 3 Möhren, 1 Stange Lauch, 1 Liter Brühe"),
        "pantry": ("vorrat", "Zeigt, welche Lebensmittel im Haus sind.", {}, "500 g Kartoffeln, 3 Möhren, 1 Liter Brühe"),
        "minus": ("abziehen", "Zieht den Vorrat vom Bedarf ab und nennt, was fehlt.", {"bedarf": "Zutaten laut Rezept, mit Mengen", "vorrat": "Lebensmittel im Haus, mit Mengen"}, None),
        "compare": ("vergleich", "Vergleicht das Rezept mit dem Vorrat und nennt, was fehlt.", {"gericht": "Name des Gerichts"}, "Es fehlen: "),
        "list": ("einkaufszettel", "Schreibt den Einkaufszettel.", {"text": "Was gekauft werden muss, mit Mengen"}, "Gespeichert."),
        "dish": "kartoffelsuppe", "no recipe": "Dieses Rezept habe ich nicht.", "unknown": "Dieses Werkzeug gibt es nicht.", "unreadable": "Das konnte ich nicht lesen.", "nothing": "Es fehlt nichts.", "missing": ("300 g Kartoffeln", "1 Stange Lauch"),
    },
    "en": {
        "open": "I'm cooking potato soup for four people tonight. Write what I still need for it on the shopping list.",
        "exact": "I'm cooking potato soup for four people tonight. Look up in the recipe what I need, and in the pantry what I have. Then write what is still missing on the shopping list.",
        "recipe": ("recipe", "Looks up a recipe and names the ingredients.", {"dish": "Name of the dish"}, "800 g potatoes, 3 carrots, 1 leek, 1 litre stock"),
        "pantry": ("pantry", "Shows which food is in the house.", {}, "500 g potatoes, 3 carrots, 1 litre stock"),
        "minus": ("subtract", "Subtracts what is in the pantry from what is needed and names what is missing.", {"needed": "Ingredients in the recipe, with amounts", "pantry": "Food in the house, with amounts"}, None),
        "compare": ("compare", "Compares the recipe with the pantry and names what is missing.", {"dish": "Name of the dish"}, "Missing: "),
        "list": ("shopping_list", "Writes the shopping list.", {"text": "What has to be bought, with amounts"}, "Saved."),
        "dish": "potato soup", "no recipe": "I don't have that recipe.", "unknown": "There is no such tool.", "unreadable": "I could not read that.", "nothing": "Nothing is missing.", "missing": ("300 g potatoes", "1 leek"),
    },
}
def tools(lang, extra):
    keys = ["recipe", "pantry", *extra, "list"]
    return [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {k: {"type": "string", "description": v} for k, v in p.items()}, "required": list(p)}}} for n, d, p, _ in (WORDS[lang][k] for k in keys)]
def amounts(text):
    """Reads "800 g Kartoffeln" as well as "Kartoffeln: 800 g": what it is, and how many."""
    found = {}
    for part in re.split(r"[,;\n]|\bund\b|\band\b", re.sub(r"(?i)^\s*(buy|need|kaufen?)\b|(sind noch nicht im Haus)?\.\s*$", "", str(text))):
        n = re.search(r"\d+", part)
        if n: found[" ".join(sorted(re.findall(r"[^\W\d]+", part.lower())))] = (int(n[0]), part.replace(n[0], "", 1).strip(" :-"))
    return found
def carry_out(lang, name, given):
    """What the program answers when the model asks for a tool."""
    w = WORDS[lang]; given = given if isinstance(given, dict) else {}
    if name in (w["recipe"][0], w["compare"][0]) and w["dish"] not in " ".join(map(str, given.values())).lower(): return w["no recipe"]
    if name == w["minus"][0]: return subtract(w, *(given.get(k) for k in w["minus"][2]))
    if name == w["compare"][0]: return w["compare"][3] + subtract(w, w["recipe"][3], w["pantry"][3])
    return next((w[k][3] for k in ("recipe", "pantry", "list") if w[k][0] == name), w["unknown"])
def subtract(w, needed, there):
    need, have = amounts(needed), amounts(there)
    if not need: return w["unreadable"]
    left = [(n - have.get(k, (0,))[0], what) for k, (n, what) in need.items()]
    return ", ".join(f"{n} {what}" for n, what in left if n > 0) or w["nothing"]
def judge(lang, text):
    """right: exactly what is missing; everything: the whole recipe, as if nobody had looked into the pantry; other: anything else."""
    w, got = WORDS[lang], {k: n for k, (n, _) in amounts(text).items()}; plain = lambda s: {k: n for k, (n, _) in amounts(s).items()}
    return "right" if got == plain(", ".join(w["missing"])) else "everything" if got == plain(w["recipe"][3]) else "other"

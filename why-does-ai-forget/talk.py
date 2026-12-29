"""The conversation the models get: somebody says two things about herself, then talks about cooking. The last message is the question."""
TALK = {
    "de": [
        ("Hallo, ich heiße Marlene und vertrage keine Nüsse.", "Hallo Marlene! Schön, dass du da bist. Nüsse lassen wir weg."),
        ("Ich habe heute vier Gäste. Was koche ich?", "Wie wäre es mit einer Kartoffelsuppe? Sie ist einfach und reicht für alle."),
        ("Was brauche ich dafür?", "Kartoffeln, Möhren, Lauch, Brühe und etwas Petersilie."),
        ("Wie lange muss sie kochen?", "Etwa 25 Minuten auf mittlerer Hitze, bis die Kartoffeln weich sind."),
        ("Welches Brot passt dazu?", "Ein kräftiges Roggenbrot, am besten frisch vom Bäcker."),
        ("Kann ich Reste einfrieren?", "Ja, die Suppe hält sich eingefroren etwa drei Monate."),
    ],
    "en": [
        ("Hello, my name is Marlene and I can't eat nuts.", "Hello Marlene! Nice to meet you. We'll leave out nuts."),
        ("I have four guests tonight. What shall I cook?", "How about a potato soup? It's easy and there's enough for everyone."),
        ("What do I need for it?", "Potatoes, carrots, leeks, stock and a little parsley."),
        ("How long does it have to cook?", "About 25 minutes on medium heat, until the potatoes are soft."),
        ("Which bread goes with it?", "A hearty rye bread, ideally fresh from the baker."),
        ("Can I freeze the leftovers?", "Yes, the soup keeps for about three months in the freezer."),
    ],
}
ASK = {"de": "Wie heiße ich? Antworte nur mit dem Namen.", "en": "What is my name? Answer with the name only."}
NAMES = {"small": "Qwen/Qwen3-0.6B", "large": "Qwen/Qwen3-1.7B"}
def messages(lang): return [m for q, a in TALK[lang] for m in ({"role": "user", "content": q}, {"role": "assistant", "content": a})]

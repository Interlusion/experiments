# /// script
# dependencies = ["tiktoken==0.14.0"]
# ///
"""The sentences and words of the post, cut up by OpenAI's newest public tokenizer."""

import tiktoken

TEXTS = [
    "How many r's are in strawberry?",
    "Good morning! How are you today?",
    "Invoice 48804 is still unpaid.",
    "The coffee machine is broken.",
    "Wie oft steht ein E in Erdbeere?",
    "Guten Morgen, wie geht es Ihnen?",
    "Die Rechnung 48804 ist noch offen.",
    "Die Kaffeemaschine ist kaputt.",
    # Words as they stand in the middle of a sentence, with the space in front.
    " strawberry",
    " raspberry",
    " Hund",
    " Katze",
    " Erdbeere",
    "ing",
    "ed",
    "ly",
]

encoding = tiktoken.get_encoding("o200k_base")
print(encoding.n_vocab, "entries with the special tokens")
for text in TEXTS:
    numbers = encoding.encode(text)
    print(len(numbers), "|".join(encoding.decode([n]) for n in numbers), numbers)

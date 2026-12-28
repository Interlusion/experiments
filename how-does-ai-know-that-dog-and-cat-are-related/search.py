# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","transformers","numpy"]
# ///
"""How two small open search models place whole sentences: the same thing in other words, and the opposite."""
import os, torch
from transformers import AutoModel, AutoTokenizer
torch.set_num_threads(4)
E5, QWEN = os.environ.get("E5", "intfloat/multilingual-e5-small"), os.environ.get("QWEN", "Qwen/Qwen3-Embedding-0.6B")
@torch.no_grad()
def run(name, last):
    tk = AutoTokenizer.from_pretrained(name, padding_side="left" if last else "right"); m = AutoModel.from_pretrained(name, dtype=torch.float32).eval()
    def place(T, query):
        T = [(f"Instruct: Given a question, retrieve the passage that answers it\nQuery:{t}" if query == 2 else t) + "<|endoftext|>" for t in T] if last else [("query: " if query else "passage: ") + t for t in T]
        b = tk(T, padding=True, return_tensors="pt"); h = m(**b).last_hidden_state; k = b["attention_mask"][..., None]
        return torch.nn.functional.normalize(h[:, -1] if last else (h * k).sum(1) / k.sum(1), dim=1)
    print(name)
    for a, *rest in PAIRS: x = place([a, *rest], 1); print("  ", a, [(t, round(float(x[0] @ v), 3)) for t, v in zip(rest, x[1:])])
    for q, D in SEARCH: x = place([q], 2)[0]; print("  ", q, sorted([(round(float(x @ v), 3), d) for v, d in zip(place(D, 0), D)], reverse=True)[:3])
PAIRS = [("The payment has arrived.", "The payment has not arrived.", "We received the money.", "The coffee machine is broken."),
         ("Die Zahlung ist eingegangen.", "Die Zahlung ist nicht eingegangen.", "Wir haben das Geld erhalten.", "Die Kaffeemaschine ist kaputt.")]
EN = ["Remote work is possible on two days a week.", "The office is closed on public holidays.", "Travel expenses are reimbursed within 14 days.", "Overtime has to be approved in advance.", "Defective devices are replaced by the IT department.", "Parking spaces are assigned by the front desk."]
DE = ["Mobiles Arbeiten ist an zwei Tagen pro Woche möglich.", "Das Büro ist an Feiertagen geschlossen.", "Reisekosten werden innerhalb von 14 Tagen erstattet.", "Überstunden sind vorab zu genehmigen.", "Defekte Geräte tauscht die IT-Abteilung aus.", "Parkplätze vergibt der Empfang."]
SEARCH = [("Am I allowed to work from home?", EN), ("My laptop is broken. Who helps?", EN), ("Where can I leave my car?", EN), ("Darf ich zu Hause arbeiten?", DE), ("Mein Laptop ist kaputt. Wer hilft?", DE), ("Wo kann ich mein Auto abstellen?", DE)]
run(E5, False); run(QWEN, True)

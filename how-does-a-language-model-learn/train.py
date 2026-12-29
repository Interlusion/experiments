# /// script
# requires-python = ">=3.12"
# dependencies = ["torch","numpy"]
# ///
"""Trains the tiny model and keeps what it can do along the way: guesses on unseen sentences and sentences of its own. Usage: train.py de [learning steps]"""
import json, math, sys, time, torch, torch.nn.functional as F
from tiny import SPAN, Tiny, sentences
lang = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 10_000; BATCH = 64; TOP = 2e-3
KEEP = [k for k in (0, 1, 3, 10, 30, 100, 300, 1000, 3000, 10_000, 30_000) if k <= N]
learn, test = sentences(lang); torch.manual_seed(1); m = Tiny(lang); size = sum(p.numel() for p in m.parameters())
text = m.encode("\n" + "\n".join(learn) + "\n"); T = m.encode("\n" + "\n".join(test) + "\n"); T = T[:len(T) // (SPAN + 1) * (SPAN + 1)].view(-1, SPAN + 1)[:600]
print(lang, f"{len(learn)} sentences, {len(text) / 1e6:.1f} million letters, {len(m.letters)} different ones, {size} numbers to adjust", flush=True)
opt = torch.optim.AdamW(m.parameters(), lr=TOP, betas=(0.9, 0.95), weight_decay=0.05, fused=True); g = torch.Generator().manual_seed(2)
def look():
    with torch.no_grad(): z = m(T[:, :-1]); y = T[:, 1:]
    return {"right": round(float((z.argmax(-1) == y).float().mean()) * 100, 1), "loss": round(float(F.cross_entropy(z.flatten(0, 1), y.flatten())), 3)}
out = []; spent = 0.0; t = time.time()
for k in range(N + 1):
    if k in KEEP:
        spent += time.time() - t; torch.save(m.state_dict(), f"out/{lang}_{k}.pt"); out.append({"steps": k, "seconds": round(spent), **look(), "writes": m.write(12, 7)})
        print(k, f"{spent:.0f}s", out[-1]["right"], out[-1]["loss"], out[-1]["writes"][:4], flush=True); t = time.time()
    if k == N: break
    for o in opt.param_groups: o["lr"] = TOP * min((k + 1) / 100, 0.05 + 0.95 * (1 + math.cos(math.pi * k / N)) / 2)
    i = torch.randint(len(text) - SPAN - 1, (BATCH,), generator=g); b = text[i[:, None] + torch.arange(SPAN + 1)]
    loss = F.cross_entropy(m(b[:, :-1]).flatten(0, 1), b[:, 1:].flatten()); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1); opt.step()
json.dump({"sentences": len(learn), "letters": len(text), "alphabet": len(m.letters), "numbers": size, "letters_per_step": BATCH * SPAN, "stages": out}, open(f"train_{lang}.json", "w"), ensure_ascii=False, indent=1)

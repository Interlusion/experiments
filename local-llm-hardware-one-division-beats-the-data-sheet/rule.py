"""The rule 0.9 x bandwidth + 4 ms: fitted on Llama 2 7B, tested on the other models."""

import json
import math
import statistics as st

R = json.load(open("rows.json"))


def fit(rows, w=lambda r: 1):
    best = None
    for e in [x / 200 for x in range(120, 201)]:
        for t0 in [x / 10 for x in range(0, 100)]:
            s = sum(
                w(r) * abs(math.log(1 / (r["gb"] / (e * r["bw"]) + t0 / 1000) / r["tg"]))
                for r in rows
            )
            if best is None or s < best[0]:
                best = (s, e, t0)
    return best[1:]


def rep(rows, e, t0, name):
    q = sorted(1 / (r["gb"] / (e * r["bw"]) + t0 / 1000) / r["tg"] for r in rows)
    n = len(q)
    print(
        f"{name}: n={n} e={e} t0={t0} pred/meas p10 {q[n // 10]:.2f} med {st.median(q):.2f} p90 {q[min(n - 1, 9 * n // 10)]:.2f} min {q[0]:.2f} max {q[-1]:.2f} | within 20%: {100 * sum(abs(x - 1) <= 0.2 for x in q) / n:.0f}%  within 30%: {100 * sum(abs(x - 1) <= 0.3 for x in q) / n:.0f}%"
    )


L = [r for r in R if r["model"].startswith("Llama 2")]
O = [r for r in R if not r["model"].startswith("Llama 2")]
e, t0 = fit(L)
rep(L, e, t0, "fit on Llama 2 7B, in sample")
rep(O, e, t0, "tested on the other models")
rep([r for r in O if r["moe"]], e, t0, "  of which MoE")
rep([r for r in O if not r["moe"]], e, t0, "  of which dense")
e, t0 = fit(R)
rep(R, e, t0, "fit on all")
rep(R, 0.9, 4, "rounded 0.9 / 4 ms")
rep([r for r in R if r["moe"]], 0.9, 4, "rounded, MoE")
# constant-ratio model for comparison
for k in (0.6, 0.7, 0.77):
    q = sorted(k * r["bound"] / r["tg"] for r in R)
    n = len(q)
    print(
        "constant ratio",
        k,
        "within 20%:",
        round(100 * sum(abs(x - 1) <= 0.2 for x in q) / n),
        "p10",
        round(q[n // 10], 2),
        "p90",
        round(q[9 * n // 10], 2),
    )
for nm, f in [
    ("Apple M1-M4", lambda r: r["machine"][:2] in ("M1", "M2", "M3", "M4")),
    ("Apple M5/M6", lambda r: r["machine"][:2] in ("M5", "M6")),
    ("NVIDIA", lambda r: "RTX" in r["machine"] or "Spark" in r["machine"]),
    ("AMD", lambda r: r["machine"][:2] in ("RX", "AI")),
]:
    s = [r for r in R if f(r)]
    e, t0 = fit(s)
    rep(s, e, t0, "fit " + nm)
    rep(s, 0.9, 4, "   rounded rule on " + nm)
print(
    "max measured",
    max(r["tg"] for r in R),
    "machines",
    len({r["machine"] for r in R}),
    "bw",
    min(r["bw"] for r in R),
    max(r["bw"] for r in R),
    "llama rows",
    len(L),
)
slow = [r["pct"] for r in R if r["bound"] <= 50]
print("bound<=50: n", len(slow), min(slow), max(slow), st.median(slow))
fast = [r["pct"] for r in R if r["bound"] >= 200]
print("bound>=200: n", len(fast), min(fast), max(fast), st.median(fast))
# prompt speed: pp of Llama 2 7B Q4_0 on the same machine, scaled by active parameters
base = {
    "M5 Ultra 80c": 4944.66,
    "DGX Spark": 3062.31,
    "M2 Ultra 76c": 1238.48,
    "RTX 5090": 14073.41,
    "RTX PRO 6000": 14854.63,
    "RTX 5080": 8297.36,
    "RTX 5070 Ti": 6952.38,
    "RTX 5060 Ti": 3737.25,
    "M3 Ultra": 1471.24,
    "M4 Max (36GB)": 713.93,
    "M1 Max": 530.06,
    "M1 Pro": 266.25,
}


def b(m):
    m2 = m.replace("Pro 6000", "PRO 6000").replace("M2 Ultra (1", "M2 Ultra 76c (1")
    for k, v in base.items():
        if k in m2:
            return v


out = {True: [], False: []}
for r in O:
    x = r["pp"] / (b(r["machine"]) * 6.74 / r["act"])
    out[r["moe"]].append(x)
    print(f"  {r['machine']:36}{r['model']:32} pp {r['pp']:8.0f} meas/est {x:.2f}")
for k, v in out.items():
    print(
        "moe" if k else "dense",
        len(v),
        "min",
        round(min(v), 2),
        "med",
        round(st.median(v), 2),
        "max",
        round(max(v), 2),
    )

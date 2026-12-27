"""Napkin bound vs. published measurements. Reads the downloaded sources only.
bound = memory bandwidth (GB/s) / GB read per token
GB read per token: dense = file size; MoE = file size * active / total params."""

import json
import math
import os
import re
import statistics as st

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
rd = lambda f: open(f"{S}/{f}", encoding="utf-8", errors="replace").read()
G = 1.073741824
rows = []  # source, machine, bw, model, gb per token, moe, measured tg, pp, active params, ctx
L7 = {"F16": 12.55 * G, "Q8_0": 6.67 * G, "Q4_0": 3.56 * G}


def add(src, mach, bw, model, gb, moe, tg, pp=None, act=None):
    rows.append(
        dict(
            src=src,
            machine=mach,
            bw=bw,
            model=model,
            gb=round(gb, 3),
            moe=moe,
            tg=tg,
            pp=pp,
            act=act,
        )
    )


# A. Apple thread, summary table
line = [l for l in rd("d4167.txt").split("\n") if l.startswith("| Summary")][0]
line = line.split("plot.py")[0]
for part in re.split("[✅🟥🟨]", line)[1:]:
    m = re.match(
        r"\s*(M\d(?: Pro| Max| Ultra)?) (\d) (\d+) (\d+)((?: [\d.]+){4,6}) (\w+)\s*$", part
    )
    if not m:
        continue
    chip, _, bw, cores, nums, build = m.groups()
    n = [float(x) for x in nums.split()]
    q = ["F16", "Q8_0", "Q4_0"][3 - len(n) // 2 :]
    for i, k in enumerate(q):
        add(
            "llama.cpp #4167",
            f"{chip} {cores}c",
            1200 if bw == "1228" else int(bw),
            f"Llama 2 7B {k}",
            L7[k],
            False,
            n[2 * i + 1],
            n[2 * i],
            6.74,
        )
# B. CUDA board, no FA; bandwidth from nvidia.com
nv = {
    "RTX 5090": 1792,
    "RTX PRO 6000 Blackwell": 1792,
    "RTX 5080": 960,
    "RTX 5070 Ti": 896,
    "RTX 5070": 672,
    "RTX 5060 Ti": 448,
    "DGX Spark": 273,
}
t = rd("d15013.txt")
t = t[t.find("(no FA)") : t.find("(with FA)")]
for k, bw in nv.items():
    m = re.search(re.escape(k) + r" \d+ GB / \S+(?: / \d+ bit)? ([\d.]+) ± [\d.]+ ([\d.]+) ±", t)
    add(
        "llama.cpp #15013",
        k,
        bw,
        "Llama 2 7B Q4_0",
        L7["Q4_0"],
        False,
        float(m[2]),
        float(m[1]),
        6.74,
    )
# C. ROCm board, no FA; bandwidth from amd.com
amd = {
    "RX 7900 XTX": 960,
    "RX 9070 XT": 640,
    "RX 7800 XT": 624,
    "RX 9060 XT": 320,
    "AI Max+ 395": 256,
}
t = rd("d15021.txt")
t = t[t.find("(no FA)") : t.find("(with FA)")]
for k, bw in amd.items():
    m = re.search(
        re.escape(k) + r" \d+ GB / \S+(?: / \d+ bit)? ([\d.]+) [±+] [\d.]+ ([\d.]+) [±+]", t
    )
    add(
        "llama.cpp #15021",
        k,
        bw,
        "Llama 2 7B Q4_0",
        L7["Q4_0"],
        False,
        float(m[2]),
        float(m[1]),
        6.74,
    )
# D. gpt-oss guide #15396
O20 = 11.27 * G * 3.6 / 20.91
O120 = 59.02 * G * 5.1 / 116.83
dev = {
    "M3 Ultra (512GB, 80 GPU cores)": 800,
    "M2 Ultra (192GB, 76 GPU cores)": 800,
    "M2 Ultra (192 GB, 76 GPU cores)": 800,
    "M4 Max (36GB)": 410,
    "M1 Max (64GB)": 400,
    "M1 Pro (32GB)": 200,
    "RTX Pro 6000 (96GB)": 1792,
    "NVIDIA GeForce RTX 5060 Ti (16GB)": 448,
    "NVIDIA GeForce RTX 5070 Ti (16GB)": 896,
    "NVIDIA GeForce RTX 5080 (16GB)": 960,
    "NVIDIA GeForce RTX 5090 (32GB)": 1792,
}
t = rd("d15396.txt")
t = t[: t.find("Replies:")]
for m in re.finditer(r"Benchmarks on (.{5,90}?)\s+for `gpt-oss-(\d+)b`", t):
    if m[1] not in dev:
        continue
    seg = t[m.end() : m.end() + 3500]
    n = seg.find("Benchmarks on")
    seg = seg[:n] if n > 0 else seg
    tg = float(re.search(r"tg128 ([\d.]+)", seg)[1])
    pp = float(re.search(r"pp2048 ([\d.]+)", seg)[1])
    b = m[2] == "120"
    add(
        "llama.cpp #15396",
        m[1],
        dev[m[1]],
        f"gpt-oss {m[2]}b",
        O120 if b else O20,
        True,
        tg,
        pp,
        5.1 if b else 3.6,
    )
# E. llama.cpp/benches
act = {
    "gpt-oss 20B": (O20, 3.6, True),
    "gpt-oss 120B": (O120, 5.1, True),
    "qwen3moe 30B.A3B Q8_0": (30.25 * G * 3.3 / 30.53, 3.3, True),
    "qwen2 7B Q8_0": (7.54 * G, 7.62, False),
    "gemma3 4B Q4_0": (2.35 * G, 3.88, False),
}
for f, mach, bw in [("dgx-spark.md", "DGX Spark", 273), ("mac-m2-ultra.md", "M2 Ultra 76c", 800)]:
    t = rd(f)
    for k, (gb, a, moe) in act.items():
        tg = float(re.search(r"\| " + re.escape(k) + r"[^\n]*\|\s+tg32 \|\s+([\d.]+)", t)[1])
        pp = float(re.search(r"\| " + re.escape(k) + r"[^\n]*\|\s+pp2048 \|\s+([\d.]+)", t)[1])
        add(f"llama.cpp benches/{f}", mach, bw, k, gb, moe, tg, pp, a)
# F. M5 Ultra data set (depth 512, f16 KV)
A = {
    "Qwen3.6 35B-A3B": (3.0, 35.95),
    "gpt-oss 20B": (3.6, 20.91),
    "Mistral-Large-4-1T-A52B": (52, None),
    "Flint 40B-A2.5B": (2.5, 40),
}
P = {
    "Humanizer 12B": 12,
    "Qwen3.8 27B": 27,
    "Gemma 4 31B": 31.3,
    "Devstral Small 2 24B": 24,
    "Nanbeige4.3 33B": 33,
}
for l in rd("m5u_long.jsonl").splitlines():
    r = json.loads(l)
    if r["prompt_tokens"] != 512 or r["kv_type"] != "f16" or not r.get("decode_tps"):
        continue
    n = r["model"]
    moe = n in A
    gb = r["size_gb"] * (A[n][0] / A[n][1] if moe else 1)
    add(
        "m5-ultra-llm-bench",
        "M5 Ultra 80c",
        1200,
        f"{n} {r['runtime']}",
        gb,
        moe,
        r["decode_tps"],
        r["prefill_tps"],
        A[n][0] if moe else P[n],
    )
for r in rows:
    r["bound"] = r["bw"] / r["gb"]
    r["pct"] = 100 * r["tg"] / r["bound"]
json.dump(rows, open(f"{S}/../rows.json", "w"), indent=1)
if __name__ == "__main__":

    def q(v):
        v = sorted(v)
        return f"n={len(v)} min {v[0]:.0f} q1 {v[len(v) // 4]:.0f} med {st.median(v):.0f} q3 {v[3 * len(v) // 4]:.0f} max {v[-1]:.0f}"

    print("all", q([r["pct"] for r in rows]))
    print("dense", q([r["pct"] for r in rows if not r["moe"]]))
    print("moe", q([r["pct"] for r in rows if r["moe"]]))
    for lo, hi in [(0, 10), (10, 25), (25, 50), (50, 100), (100, 200), (200, 400), (400, 2000)]:
        for moe in (False, True):
            v = [r["pct"] for r in rows if lo <= r["bound"] < hi and r["moe"] == moe]
            if v:
                print(f"bound {lo}-{hi} moe={moe}", q(v))
    # t = gb/(e*bw) + t0
    best = None
    for e in [x / 100 for x in range(60, 101)]:
        for t0 in [x / 4 for x in range(0, 40)]:
            err = [
                abs(math.log((1 / (r["gb"] / (e * r["bw"]) + t0 / 1000)) / r["tg"])) for r in rows
            ]
            s = sum(err) / len(err)
            if best is None or s < best[0]:
                best = (s, e, t0)
    print("fit", best)
    s, e, t0 = best
    rat = sorted((1 / (r["gb"] / (e * r["bw"]) + t0 / 1000)) / r["tg"] for r in rows)
    print(
        "fit ratio pred/meas",
        rat[0],
        rat[len(rat) // 10],
        st.median(rat),
        rat[9 * len(rat) // 10],
        rat[-1],
    )
    for r in sorted(rows, key=lambda r: r["bound"]):
        print(
            f"{r['bound']:7.1f} {r['tg']:7.1f} {r['pct']:4.0f}%  {'MoE' if r['moe'] else '   '} {r['machine']:34} {r['model']:34} {1000 / r['tg'] - 1000 * r['gb'] / r['bw']:5.1f} ms over"
        )

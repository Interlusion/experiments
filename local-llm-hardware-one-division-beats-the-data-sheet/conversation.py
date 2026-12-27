"""KV term: bound with the cache at depth, then rule 0.9/4ms, against measured decode at depth (M5 Ultra set, Spark, M2 Ultra)."""

import json
import re
import statistics as st

G = 1.073741824
KV = {
    "Qwen3.8 27B": 16 * 2 * 4 * 256 * 2,
    "Devstral Small 2 24B": 40 * 2 * 8 * 128 * 2,
    "Qwen3.6 35B-A3B": 10 * 2 * 2 * 256 * 2,
    "gpt-oss 20B": 12 * 2 * 8 * 64 * 2,
}
ACT = {"Qwen3.6 35B-A3B": 3 / 35.95, "gpt-oss 20B": 3.6 / 20.91}
res = []
for l in open("data/m5u_long.jsonl"):
    r = json.loads(l)
    m = r["model"]
    if m not in KV or r["kv_type"] != "f16" or not r.get("decode_tps"):
        continue
    gb = r["size_gb"] * ACT.get(m, 1) + KV[m] * r["prompt_tokens"] / 1e9
    p = 1 / (gb / (0.9 * 1200) + 0.004)
    res.append((p / r["decode_tps"], m not in ACT, r["prompt_tokens"]))
    if r["prompt_tokens"] in (512, 32768, 131072):
        print(
            f"M5 Ultra {m:22}{r['runtime']:10}{r['prompt_tokens']:7} meas {r['decode_tps']:6.1f} rule {p:6.1f} noKV {1 / ((gb - KV[m] * r['prompt_tokens'] / 1e9) / (1080) + 0.004):6.1f}"
        )
for f, mach, bw in [("dgx-spark.md", "Spark", 273), ("mac-m2-ultra.md", "M2 Ultra", 800)]:
    t = open("data/" + f).read()
    for k, gb0, kv, d in [
        ("gpt-oss 120B", 59.02 * G * 5.1 / 116.83, 18 * 2 * 8 * 64 * 2, False),
        ("gpt-oss 20B", 11.27 * G * 3.6 / 20.91, 12 * 2 * 8 * 64 * 2, False),
        ("qwen3moe 30B.A3B Q8_0", 30.25 * G * 3.3 / 30.53, 48 * 2 * 4 * 128 * 2, False),
        ("qwen2 7B Q8_0", 7.54 * G, 28 * 2 * 4 * 128 * 2, True),
    ]:
        for dep in (0, 8192, 32768):
            tag = "tg32" if not dep else f"tg32 @ d{dep}"
            tg = float(
                re.search(r"\| " + re.escape(k) + r"[^\n]*\|\s+" + tag + r" \|\s+([\d.]+)", t)[1]
            )
            gb = gb0 + kv * dep / 1e9
            p = 1 / (gb / (0.9 * bw) + 0.004)
            res.append((p / tg, d, dep))
            if dep != 8192:
                print(
                    f"{mach:9}{k:24}{dep:7} meas {tg:6.1f} rule {p:6.1f} noKV {1 / (gb0 / (0.9 * bw) + 0.004):6.1f}  pct of bound {100 * tg / (bw / gb):.0f}"
                )
for d in (True, False):
    v = sorted(x for x, dd, _ in res if dd == d)
    print(
        "dense" if d else "moe", len(v), "min %.2f med %.2f max %.2f" % (v[0], st.median(v), v[-1])
    )

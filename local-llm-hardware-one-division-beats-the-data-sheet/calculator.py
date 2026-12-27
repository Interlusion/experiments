"""What the calculator of the post answers for every machine and model in its lists."""

B = {4: 0.5625, 8: 1.0625, 16: 2}
M = {
    "office": (89.6, 64, 1, 267),
    "strix": (256, 128, 1, 1487),
    "spark": (273, 128, 1, 3062),
    "m5pro": (307, 64, 1, 1340),
    "m5max": (614, 128, 1, 3220),
    "m5ultra": (1200, 512, 1, 4945),
    "5060ti": (448, 16, 0, 3737),
    "5090": (1792, 32, 0, 14073),
    "pro6000": (1792, 96, 0, 14855),
}
D = {
    "8": (8.2, 8.2, 147456),
    "27": (27.8, 27.8, 65536),
    "70": (70.6, 70.6, 327680),
    "35moe": (35, 3, 20480),
    "117moe": (117, 5.1, 36864),
    "1000moe": (1000, 52, 82944),
}
for bits in (4, 8):
    for d, (tot, act, kv) in D.items():
        for m, (bw, mem, sh, r) in M.items():
            rd = lambda c: act * B[bits] + kv * c / 1e9
            ex = lambda c: 1 / (rd(c) / (0.9 * bw) + 0.004)
            pp = r * 6.74 / act * (0.6 if act < tot else 1)
            w = tot * B[bits]
            fit = w + kv * 4e4 / 1e9 <= mem * (0.75 if sh else 0.95)
            print(
                f"{bits}b {d:8}{m:9}{'fit' if fit else ' - '} bound0 {bw / rd(0):6.1f} bound40K {bw / rd(4e4):6.1f} exp0 {ex(500):6.1f} exp40K {ex(4e4):6.1f} pp {pp:7.0f} chat {500 / pp:5.1f}+{400 / ex(500):5.1f} cold {4e4 / pp:7.1f}+{400 / ex(4e4):6.1f} task {39 * (500 / pp + 400 / ex(4e4)) / 60:6.1f}/{39 * (4e4 / pp + 400 / ex(4e4)) / 60:6.1f} min"
            )

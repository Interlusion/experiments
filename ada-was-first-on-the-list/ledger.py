import re

t = open("data/food-queue.md").read()
print("words", len(t.split()), "chars", len(t), "headings", len(re.findall(r"^## ", t, re.M)))
print(
    "Ines mentions of own stats:",
    len(re.findall(r"Ines[^.\n]{0,40}?16\.3\d*", t)),
    len(re.findall(r"16\.3\d+", t)),
    "stationary",
    len(re.findall("stationary", t)),
    "no unread",
    len(re.findall(r"no unread", t)),
)
# unwrap times
secs = re.split(r"^(?=## |# )", t, flags=re.M)
last = None
base = 0
prev = -1
day = 0
for s in secs:
    h = s.split("\n")[0]
    m = re.search(r"time ?(\d+)", h)
    if not m:
        continue
    v = int(m.group(1))
    if v < prev - 500:
        day += 1
    prev = v
    # tick 0 of first dawn cycle at run minute 14:46 (13495 at 26:02)
    ticks = day * 24000 + v
    mins = (26 + 2 / 60) - 13495 / 1200 + ticks / 1200
    print(f"{mins:6.1f}  day{day} {v:6d} {h[:70]}")

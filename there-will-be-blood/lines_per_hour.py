# Hourly added .blood lines for the figure's data file: 88 full UTC hours from 22 Dec 2026, 20:00.
# Usage: lines_per_hour.py numstat.txt
import collections as C
import sys

START = 1797969600  # 2026-12-22T20:00:00Z
HOURS = 88
add = C.Counter()
commit = None
for line in open(sys.argv[1]):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3:
        if p[0] != "-" and not commit[0].startswith("2d107f13"):
            add[(int(commit[1]) - START) // 3600] += int(p[0])
    elif line.strip():
        commit = line.strip().split("|")
values = [add[h] for h in range(HOURS)]
assert min(add) >= 0, min(add)
print("outside the full hours:", {h: n for h, n in add.items() if h >= HOURS}, file=sys.stderr)
print(
    "sum",
    sum(values),
    "over 1500:",
    sum(v > 1500 for v in values),
    "zero:",
    values.count(0),
    "max",
    max(values),
    values.index(max(values)),
    file=sys.stderr,
)
print("""// Lines added to `.blood` files of github.com/anomalyco/blood per full hour (UTC,
// committer date), from the release on 22 December 2026 to commit 5553fb19.
// Counted with `git log -M --numstat`; the release commit itself is left out.
// Method and script: docs/research/there-will-be-blood.md

/** The first of the hours below. */
export const START = "2026-12-22T20:00:00Z";

export const linesPerHour: readonly number[] = [""")
for i in range(0, HOURS, 10):
    print("  " + ", ".join(str(v) for v in values[i : i + 10]) + ",")
print("];")

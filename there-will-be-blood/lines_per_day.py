# Lines added and removed in .blood files per day, from `git log --numstat` (see README.md).
# Clock: committer date, UTC. The release import 2d107f13 is kept apart.
import collections as C
import datetime as D
import sys

IMPORT = "2d107f13"
day = C.defaultdict(lambda: [0, 0, 0])
commit = None
moves = 0
for line in open(sys.argv[1]):
    line = line.rstrip("\n")
    if not line:
        continue
    p = line.split("\t")
    if len(p) != 3:
        h, t, name = line.split("|")
        commit = (h, int(t), name)
        key = (
            "import"
            if h.startswith(IMPORT)
            else D.datetime.fromtimestamp(int(t), D.timezone.utc).strftime("%m-%d")
        )
        day[key][2] += 1
        continue
    if p[0] == "-":
        continue
    day[key][0] += int(p[0])
    day[key][1] += int(p[1])
for k in sorted(day):
    a, d, n = day[k]
    print(k, "commits", n, "added", a, "removed", d, "net", a - d)
rest = [v for k, v in day.items() if k != "import"]
print(
    "after import: added",
    sum(v[0] for v in rest),
    "removed",
    sum(v[1] for v in rest),
    "net",
    sum(v[0] - v[1] for v in rest),
)

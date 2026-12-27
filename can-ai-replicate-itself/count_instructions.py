"""Counts the instructions that pass the junction and enter the arm."""

from loop import start, step

g = start()
J = (8, 8)
passed = []
core1 = lambda g: sum(1 for v in g.values() if v == 1)
prev = g
ext = []
turn = []
for t in range(0, 152):
    if g.get(J, 0) in (4, 7, 5, 6):
        passed.append((t, g.get(J)))
    if t < 151:
        g = step(g)
print(len(passed), passed)
# signals entering arm cell (9,8)
g = start()
arm = []
for t in range(0, 152):
    if g.get((9, 8), 0) in (4, 7, 5, 6, 3):
        arm.append((t, g[(9, 8)]))
    g = step(g)
print("arm", len(arm), arm)

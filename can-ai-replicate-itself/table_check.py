"""Golly's rule table against Table I of Langton's paper."""

import re

from loop import RULES, rots

s = open("data/langton84.txt").read()
a = s.index("Transition function table")
b = s.index("Neighborhoods are read")
ent = re.findall(r"(\d{5})->(\S)", s[a:b])
P = {k: (1 if v in "I|l" else int(v)) for k, v in ent}
print("paper entries", len(ent), len(P))
canon = lambda k: min(rots(k))
G = {canon(k): v for k, v in RULES.items()}
Q = {canon(k): v for k, v in P.items()}
print(len(G), len(Q))
print("differences", [(k, G.get(k), Q.get(k)) for k in set(G) | set(Q) if G.get(k) != Q.get(k)])

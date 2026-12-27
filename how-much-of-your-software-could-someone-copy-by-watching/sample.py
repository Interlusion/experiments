"""Draw a simple random sample of the collected issues and print it for reading.
usage: sample.py <issues dir> <n> <seed> [from] [to]"""

import glob
import json
import random
import re
import sys

d, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
its = {i["number"]: i for f in glob.glob(d + "/*.json") for i in json.load(open(f))["items"]}
pick = random.Random(seed).sample(sorted(its), n)
a, b = (int(x) for x in (sys.argv[4:6] or (0, n)))
print("population", len(its))
for k, num in enumerate(pick[a:b], a + 1):
    i = its[num]
    body = re.sub(r"<[^>]+>|https?://\S+|[#*`>\-|]{1,}", " ", i["body"] or "")
    print(
        f"{k}. #{num} {i['author_association'][:4]} {','.join(i['labels'])[:60]} | {i['title'][:150]} || {re.sub(r'\s+', ' ', body)[:330]}"
    )

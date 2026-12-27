"""All PhotoCraft issues through GitHub's public search API, one day at a time.

Unauthenticated, at a pace well under the published limit of 10 searches a minute.
usage: fetch_issues.py <outdir>
"""

import datetime as dt
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

out = pathlib.Path(sys.argv[1])


def get(q, page):
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": q, "per_page": 100, "page": page, "sort": "created", "order": "asc"}
    )
    for _ in range(30):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": "issue-sampler"}), timeout=60
            ) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (403, 429, 502, 503):
                raise
            time.sleep(30)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(20)
    raise SystemExit("gave up")


day, last = dt.date(2026, 9, 30), dt.date(2026, 12, 24)
while day <= last:
    f = out / f"{day}.json"
    if not f.exists():
        items, page, total = [], 1, None
        while True:
            d = get(f"repo:storytold/photocraft is:issue created:{day}", page)
            total = d["total_count"]
            items += [
                {
                    k: i.get(k)
                    for k in (
                        "number",
                        "title",
                        "body",
                        "state",
                        "state_reason",
                        "created_at",
                        "closed_at",
                        "author_association",
                        "comments",
                    )
                }
                | {
                    "labels": [l["name"] for l in i["labels"]],
                    "type": i["user"]["type"],
                    "user_hash": hash(i["user"]["login"]) % 10**9,
                }
                for i in d["items"]
            ]
            time.sleep(8)
            if len(items) >= min(total, 1000) or not d["items"]:
                break
            page += 1
        f.write_text(json.dumps({"total": total, "items": items}))
        print(day, total, len(items), flush=True)
    day += dt.timedelta(days=1)
print("done", flush=True)

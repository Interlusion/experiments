"""Counts the saved runs again, after a change to judge() in kitchen.py. Usage: python3 recount.py"""
import collections, glob, json
from kitchen import judge
for name in sorted(glob.glob("agent_*.json")):
    d = json.load(open(name)); lang = name.split("_")[2]; lists = collections.Counter((judge(lang, r["list"]) if r["list"] else "no list", r["list"]) for r in d["runs"])
    d["lists"] = collections.Counter(verdict for verdict, _ in lists.elements()); json.dump(d, open(name, "w"), ensure_ascii=False, indent=1)
    print(name, dict(d["lists"]), "| ways:", d["ways"]); [print(f"   {n:2} {v:10} {text!r}") for (v, text), n in lists.most_common()]

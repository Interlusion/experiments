# /// script
# requires-python = ">=3.12"
# dependencies = ["beautifulsoup4==4.15.0", "lxml==6.2.1"]
# ///
"""Text of a saved web page, one line per table row. usage: page_text.py page.html > page.txt"""

import sys
from bs4 import BeautifulSoup

s = BeautifulSoup(open(sys.argv[1], encoding="utf-8", errors="replace").read(), "lxml")
for t in s(["script", "style", "svg", "nav", "header", "footer"]):
    t.decompose()
for tr in s.find_all("tr"):
    cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
    tr.replace_with(s.new_string("\n| " + " | ".join(cells) + " |\n"))
import re

txt = s.get_text("\n")
txt = re.sub(r"\n\s*\n+", "\n", txt)
print(txt)

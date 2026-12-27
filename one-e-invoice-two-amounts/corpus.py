# /// script
# requires-python = ">=3.12"
# dependencies = ["haflinger==0.7.2", "pypdfium2==5.16.0"]
# ///
import collections
import glob
import hashlib
import json
from pathlib import Path

import compare
from haflinger import is_valid, read_invoice, validate
from haflinger.pdf import extract_xml

rows = []
seen = set()
st = collections.Counter()
for f in sorted(glob.glob("data/corpus/**/*", recursive=True)):
    if not f.lower().endswith(".pdf"):
        continue
    b = Path(f).read_bytes()
    st["pdf"] += 1
    h = hashlib.sha256(b).hexdigest()
    if h in seen:
        st["duplicate"] += 1
        continue
    seen.add(h)
    try:
        x = extract_xml(b)
    except Exception as e:
        st["no xml: " + type(e).__name__] += 1
        continue
    try:
        inv = read_invoice(b).invoice
    except Exception as e:
        st["unreadable xml: " + type(e).__name__] += 1
        rows.append((f, "unreadable", str(e)[:100]))
        continue
    try:
        t = compare.page_text(b)
    except Exception:
        st["page unreadable"] += 1
        continue
    if len(t.strip()) < 40:
        st["no text layer"] += 1
        rows.append((f, "notext", ""))
        continue
    st["compared"] += 1
    m = compare.missing(b)
    amt = [k for k in m if k.split()[0] in ("vat_total", "total_with_vat", "amount_due")]
    st["all found" if not m else "something missing"] += 1
    if amt:
        st["amount missing"] += 1
    if [k for k in m if k.startswith("total_with_vat")]:
        st["gross missing"] += 1
    try:
        v = is_valid(validate(x))
    except Exception as e:
        v = type(e).__name__
    rows.append((f, "ok" if not m else "MISS", m, v, inv.specification_id))
print(st)
for r in rows:
    if r[1] != "ok":
        print(r)
rows = [(r[0].removeprefix("data/corpus/"), *r[1:]) for r in rows]
Path("corpus-result.json").write_text(json.dumps(rows, default=str, indent=1) + "\n")

# /// script
# requires-python = ">=3.12"
# dependencies = ["haflinger==0.7.2"]
# ///
import glob
import importlib.metadata as m
from pathlib import Path

from haflinger import check_german_vat, is_valid, validate
from haflinger.pdf import extract_xml

print("haflinger", m.version("haflinger"))
for f in sorted(glob.glob("files/*.pdf")):
    x = extract_xml(Path(f).read_bytes())
    fs = validate(x)
    print(
        f,
        "valid" if is_valid(fs) else "INVALID",
        [(a.rule if hasattr(a, "rule") else a) for a in fs],
        [g for g in check_german_vat(x)],
    )

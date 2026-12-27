# /// script
# requires-python = ">=3.12"
# dependencies = ["py2bit==1.0.2"]
# ///
"""Sizes quoted in the post, measured from the downloaded files.
usage: measure.py <dl dir>"""

import gzip
import lzma
import math
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

import py2bit

dl = Path(sys.argv[1])
MB = 1e6

# 1 Genome: lengths and real bases in UCSC's copy of T2T-CHM13v2.0
tb = py2bit.open(str(dl / "genome/hs1.2bit"))
ch = tb.chroms()
nuclear_no_y = sum(v for k, v in ch.items() if k not in ("chrY", "chrM"))
withy = sum(ch.values())
print("bases without Y and M", nuclear_no_y, "bytes at 2 bit", nuclear_no_y / 4)
print("bases with Y and M", withy, "bytes at 2 bit", withy / 4)
info = tb.info()
print("2bit info", {k: v for k, v in info.items()})

# 2 Coding part: union of CDS intervals (either strand), RefSeq on hs1
iv = defaultdict(list)
with gzip.open(dl / "annot/hs1.ncbiRefSeq.gtf.gz", "rt") as f:
    for line in f:
        p = line.split("\t")
        if len(p) > 4 and p[2] == "CDS":
            iv[p[0]].append((int(p[3]) - 1, int(p[4])))


def union(rows):
    total, end = 0, -1
    for a, b in sorted(rows):
        if b <= end:
            continue
        total += b - max(a, end)
        end = b
    return total


cds = {c: union(r) for c, r in iv.items()}
cds_no_y = sum(v for c, v in cds.items() if c not in ("chrY", "chrM"))
print("CDS bases without Y", cds_no_y, "share", cds_no_y / nuclear_no_y, "bytes", cds_no_y / 4)

# 3 Linux
xz = dl / "kernel/linux-7.4.tar.xz"
files = size = 0
with tarfile.open(xz, "r|xz") as t:
    for m in t:
        if m.isfile():
            files += 1
            size += m.size
print("linux 7.4 xz", xz.stat().st_size, "files", files, "bytes", size)


# 4 + 5 Training code: Python (and shell) sources only, no tests, no docs
def code(tar, keep):
    n = b = lines = 0
    blob = []
    with tarfile.open(tar) as t:
        for m in t:
            name = m.name.split("/", 1)[-1]
            if m.isfile() and keep(name):
                data = t.extractfile(m).read()
                n += 1
                b += len(data)
                lines += data.count(b"\n")
                blob.append(data)
    return n, b, lines, len(lzma.compress(b"".join(blob), preset=9 | lzma.PRESET_EXTREME))


print(
    "nanochat (files, bytes, lines, xz)",
    code(
        dl / "nanochat/n.tar.gz",
        lambda n: n.endswith((".py", ".sh")) and not n.startswith(("tests/", "dev/")),
    ),
)
print(
    "nanochat model+optimiser+training loop",
    code(
        dl / "nanochat/n.tar.gz",
        lambda n: n in ("nanochat/gpt.py", "nanochat/optim.py", "scripts/base_train.py"),
    ),
)
print(
    "megatron/core",
    code(dl / "megatron/m.tar.gz", lambda n: n.startswith("megatron/core/") and n.endswith(".py")),
)
print(
    "megatron all python but tests",
    code(dl / "megatron/m.tar.gz", lambda n: n.endswith(".py") and not n.startswith("tests/")),
)

# 6 Wiring list of the neocortex
S = 164e12
N = 0.19 * 86.1e9


def show(name, bits):
    print(f"{name}: {bits:.1f} bit per synapse, {S * bits / 8 / 1e12:.0f} TB")


print("cortical neurons", N, "synapses per neuron", S / N)
show("plain list, 16e9 targets", math.log2(16e9))
show("random graph, no order (entropy bound)", math.log2(N * N / S) + math.log2(math.e))
for local in (1e6, 1e5):
    show(
        f"targets only among {local:.0e} neighbours (bound)",
        math.log2(local / (S / N)) + math.log2(math.e),
    )
show("one bit per synapse", 1)

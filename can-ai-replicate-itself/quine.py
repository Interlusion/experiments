"""A program that prints itself, with damage in three places."""

import os
import subprocess
import sys
import tempfile

Q = "s = 's = %r\\nprint(s %% s)'\nprint(s % s)\n"


def run(src):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "q.py")
    open(p, "w").write(src)
    r = subprocess.run([sys.executable, "-I", p], capture_output=True, text=True)
    return r.stdout, r.stderr.strip().split("\n")[-1]


def lineage(name, src, n=3):
    print("##", name)
    print(src)
    for i in range(1, n + 1):
        out, err = run(src)
        print(f"-- generation {i} same as parent: {out == src}")
        print(out, err)
        if err or not out:
            break
        src = out


lineage("original", Q)
lineage("scar in the machine", Q.rstrip("\n") + "  # scar\n")
lineage("scar in the description", "s = 's = %r\\nprint(s %% s)  # scar'\nprint(s % s)\n")
lineage("lethal scar in the description", "s = 's = %r\\nprnt(s %% s)'\nprint(s % s)\n")

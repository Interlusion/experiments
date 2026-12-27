"""Pairs of live posts -> plain prose (en, de). Same rules for both languages."""

import glob
import json
import os
import re
import sys

B = sys.argv[1].rstrip("/") + "/"  # the website's src/content/blog
FIG = "figures/"


def fm(t):
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    return m[1], t[m.end() :]


def g(f, k):
    m = re.search(rf"^{k}: *(.*)$", f, re.M)
    return m[1].split(" #")[0].strip().strip("\"'") if m else ""


def prose(t):
    t = re.sub(r"\{/\*.*?\*/\}", "", t, flags=re.S)
    t = re.sub(r"^(`{3,}|~{3,}).*?^\1\s*$", "", t, flags=re.S | re.M)  # code blocks
    t = re.sub(r"^(import|export) .*?;?$", "", t, flags=re.M)
    t = re.sub(r"<InlineMath[^>]*?/>", "", t, flags=re.S)
    t = re.sub(r"<[A-Za-z][^<>]*?/>", "", t, flags=re.S)  # self-closing components
    t = re.sub(r"</?[A-Za-z][^<>]*?>", "", t, flags=re.S)  # tags; inner prose stays
    t = re.sub(r"<https?://[^>]+>", "", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)  # images
    t = re.sub(r"\[\^[^\]]+\]:?", "", t)  # footnote marks, text stays
    t = re.sub(r"\[([^\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", t)  # links -> text
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", "", t, flags=re.M)  # table rules
    t = re.sub(
        r"^\|(.*)\|\s*$", lambda m: "\n".join(c.strip() for c in m[1].split("|")), t, flags=re.M
    )
    t = re.sub(r"^---\s*$", "", t, flags=re.M)
    t = re.sub(r"^#{1,6} ", "", t, flags=re.M)
    t = re.sub(r"^\s*> ?", "", t, flags=re.M)
    t = re.sub(r"^\s*(?:[-*]|\d+\.) +", "", t, flags=re.M)
    t = t.replace("**", "").replace("`", "")
    t = re.sub(r"(?<!\w)[_*](?=\S)|(?<=\S)[_*](?!\w)", "", t)
    t = re.sub(r"\{'([^']*)'\}|\{\"([^\"]*)\"\}", lambda m: m[1] or m[2] or " ", t)
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in t.split("\n")]
    return [l for l in lines if l]


def pairs():
    out = []
    for f in sorted(glob.glob(B + "de/*.mdx")):
        h, b = fm(open(f).read())
        if g(h, "draft") == "true":
            continue
        en = g(h, "translationOf")
        p = next(B + en + e for e in (".mdx", ".md") if os.path.exists(B + en + e))
        h2, b2 = fm(open(p).read())
        if g(h2, "draft") == "true" or FIG in b or FIG in b2:
            continue
        out.append(
            dict(
                id=en,
                de_id=os.path.basename(f)[:-4],
                author=g(h2, "author") or "Interlusion",
                en=prose(b2),
                de=prose(b),
                title_en=g(h2, "title"),
                title_de=g(h, "title"),
            )
        )
    return out


if __name__ == "__main__":
    P = pairs()
    json.dump(P, open("corpus.json", "w"), ensure_ascii=False)
    for p in P:
        print(
            len(p["en"]),
            len(p["de"]),
            "" if len(p["en"]) == len(p["de"]) else "<<<",
            p["id"],
            p["author"],
        )
    print(len(P))

# You were installed from 760 megabytes

Measurements behind the post [You were installed from 760 megabytes](https://interlusion.dev/en/blog/you-were-installed-from-760-megabytes/) ([German](https://interlusion.dev/blog/sie-wurden-aus-760-megabyte-installiert/)), online from 2 February 2027.

How large is the human genome as a file, and how large are the things the post compares it with?

`measure.py <folder>` expects these downloads in the folder:

| Path | Source |
| --- | --- |
| `genome/hs1.2bit` (812 MB) | [UCSC](https://hgdownload.soe.ucsc.edu/goldenPath/hs1/bigZips/) |
| `annot/hs1.ncbiRefSeq.gtf.gz` | UCSC, folder `genes/` next to it |
| `kernel/linux-7.4.tar.xz` | [kernel.org](https://www.kernel.org/) |
| `nanochat/n.tar.gz` | [karpathy/nanochat](https://github.com/karpathy/nanochat), commit 92d63d4 |
| `megatron/m.tar.gz` | [NVIDIA/Megatron-LM](https://github.com/NVIDIA/Megatron-LM), `main` on 24 December 2026 |

`tokens.py <tokenizer.json> <text> …` gives bytes and words per token. The post used the tokenizer of DeepSeek-V4-Pro on "Pride and Prejudice", "Faust I" and a Chinese Wikipedia article.

**Result:** 3,054,815,472 bases at two bits each are 763,703,868 bytes. The part that codes for proteins takes 9.1 megabytes, the source of Linux 7.4 takes 1.68 gigabytes.

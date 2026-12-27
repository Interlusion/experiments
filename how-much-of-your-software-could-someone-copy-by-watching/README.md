# How much of your software could someone copy by watching?

Measurements behind the post [How much of your software could someone copy by watching?](https://interlusion.dev/en/blog/how-much-of-your-software-could-someone-copy-by-watching/) ([German](https://interlusion.dev/blog/wie-viel-von-ihrer-software-kann-man-abschauen/)), online from 5 February 2027.

What is still missing in PhotoCraft, an open source image editor rebuilt from the look of Photoshop? A random sample of its issues.

```sh
mkdir -p data/issues && python3 fetch_issues.py data/issues   # one search per day, slow on purpose
python3 sample.py data/issues 150 20261224
```

`codes.json` holds the group of each issue in the sample:

| Code | Group | Issues |
| --- | --- | --- |
| `W` | visible in Photoshop | 72 |
| `O` | the copy's own faults | 46 |
| `F` | field: needed somebody else's machine, language or file to show | 17 |
| `X` | other | 15 |

**Limits:** one AI agent sorted the issues in one pass, without a second reader. The population is every issue opened from 30 September to 22 December 2026 (13,509). The two days after that were incomplete and left out, so remove their files before drawing the sample. One account opened 41 percent of all issues, which shapes the mix.

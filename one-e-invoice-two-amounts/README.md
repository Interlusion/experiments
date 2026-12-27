# One e-invoice, two amounts

Measurements behind the post [One e-invoice, two amounts](https://interlusion.dev/en/blog/one-e-invoice-two-amounts/) ([German](https://interlusion.dev/blog/eine-e-rechnung-zwei-betraege/)), online from 28 December 2026.

Does the page of a hybrid e-invoice show what its XML says? And do validators notice if it doesn't?

| Script | What it does |
| --- | --- |
| `build.py` | Builds ten test invoices: three pages times three XMLs, plus one with a swapped IBAN. Writes `pages/`, `xml/` and `files/`. |
| `validate.py` | Checks them with [Haflinger](https://github.com/Interlusion/haflinger). |
| `compare.py` | Reads the XML and the text of the page and lists what the page doesn't show. |
| `corpus.py` | Runs `compare.py` over the public ZUGFeRD corpus. Result in `corpus-result.json`. |
| `snippet.py` | The short version printed in the post. It compares only the gross total. |

```sh
git clone https://github.com/ZUGFeRD/corpus data/corpus   # used: commit 031269e9
uv run validate.py
uv run corpus.py
uv run compare.py files/page-1190_xml-11900.pdf
```

**Result:** of 151 PDFs in the corpus 123 could be compared, 117 without a finding. Six were flagged, five of them rightly. All companies in `files/` are fictional, and every page says that it is a test. The KoSIT Validator and Mustang were run by hand; their verdicts are in the post.

**Limits:** the corpus consists of test files. It says nothing about how often this happens in real invoices.

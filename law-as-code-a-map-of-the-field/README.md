# Law as Code: a map of the field

Measurements behind the post [Law as Code: a map of the field](https://interlusion.dev/en/blog/law-as-code-a-map-of-the-field/) ([German](https://interlusion.dev/blog/law-as-code-eine-landkarte/)), online from 26 January 2027.

One sentence of German tax law as a program: gains from private sales are tax-free if they stay below 1,000 euros a year (§ 23 EStG). What happens at the limit?

| Script | What it does |
| --- | --- |
| `law.py` | The sentence and the income tax tariff for 2026 (§ 32a EStG). |
| `edge.py` | Searches all incomes up to 300,000 and all gains up to 20,000 euros for places where one euro more leaves less. |
| `exact.py` | Checks the tariff against a version in exact fractions. |
| `test_law.py` | Three properties one might expect of the law. **All three tests fail, and that is the point.** |

```sh
python3 edge.py
uv run --with pytest --with hypothesis pytest test_law.py
```

**Result:** with a taxable income of 40,000 euros besides the gain, 999 euros of gain leave 999 euros and 1,000 leave 682. It is the only such place.

**Limits:** one person, whole euros, without solidarity surcharge, church tax and losses. This explains a law. It is not tax advice.

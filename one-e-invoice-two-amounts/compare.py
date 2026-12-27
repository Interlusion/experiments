# /// script
# requires-python = ">=3.12"
# dependencies = ["haflinger==0.7.2", "pypdfium2==5.16.0"]
# ///
"""Does the page show what the XML says? Reads the invoice's XML, reads the page's text, reports every key value of the XML the page doesn't show."""

import re
import sys
from decimal import Decimal
from pathlib import Path

import pypdfium2 as pdfium
from haflinger import read_invoice

NUMBER = re.compile(r"\d{1,3}(?:[.,' \u00a0\u202f\u2009]\d{3})+[.,]\d{2}(?!\d)|\d+[.,]\d{2}(?!\d)")


def page_text(pdf: bytes) -> str:
    return "\n".join(p.get_textpage().get_text_bounded() for p in pdfium.PdfDocument(pdf))


def amounts(text: str) -> set[Decimal]:
    return {Decimal(re.sub(r"\D", "", n)) / 100 for n in NUMBER.findall(text)}


def missing(pdf: bytes) -> list[str]:
    inv, text = read_invoice(pdf).invoice, page_text(pdf)
    squeezed, shown = re.sub(r"\s", "", text), amounts(text)
    out = []
    if inv.number and re.sub(r"\s", "", inv.number) not in squeezed:
        out.append(f"number {inv.number}")
    t = inv.totals
    for name in ("vat_total", "total_with_vat", "amount_due"):
        v = getattr(t, name) if t else None
        if v is not None and abs(v) not in shown and not (v == 0):
            out.append(f"{name} {v}")
    pay = inv.payment_instructions
    for c in pay.credit_transfers if pay else ():
        if c.account_id and re.sub(r"\s", "", c.account_id) not in squeezed:
            out.append(f"account {c.account_id}")
    return out


if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f, "->", missing(Path(f).read_bytes()) or "page shows what the XML says")

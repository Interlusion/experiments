# /// script
# requires-python = ">=3.12"
# dependencies = ["haflinger==0.7.2", "pypdf==7.4.2"]
# ///
"""The script printed in the post: compares only the gross total."""

import re
import sys

from haflinger import read_invoice
from pypdf import PdfReader

pdf = sys.argv[1]
invoice = read_invoice(open(pdf, "rb").read()).invoice  # the XML
total = f"{invoice.totals.total_with_vat:.2f}"

page = " ".join(p.extract_text() for p in PdfReader(pdf).pages)  # the picture
numbers = re.findall(r"\d[\d.,' ]*[.,]\d\d\b", page)

if re.sub(r"\D", "", total) not in {re.sub(r"\D", "", n) for n in numbers}:
    print(f"Stop: the XML bills {total}, and the page doesn't show it.")

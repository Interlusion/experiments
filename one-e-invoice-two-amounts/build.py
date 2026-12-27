# /// script
# requires-python = ">=3.12"
# dependencies = ["haflinger==0.7.2", "factur-x==7.10", "typst==0.15.2"]
# ///
"""Nine ZUGFeRD files: three pages times three XMLs, plus one with a swapped IBAN."""

from datetime import date
from decimal import Decimal as D
from pathlib import Path

import facturx
import typst
from haflinger import (
    Contact,
    CreditTransfer,
    Delivery,
    Identifier,
    Invoice,
    InvoiceLine,
    InvoiceWriteError,
    Note,
    Party,
    PaymentInstructions,
    Totals,
    VatBreakdown,
    write_cii,
)
from haflinger.pdf import embed, extract_xml

EN = "urn:cen.eu:en16931:2017"
IBAN = "DE89370400440532013000"  # the example IBAN of the IBAN registry
IBAN2 = "DE02120300000000202051"  # a common test IBAN
NOTE = "Testdatei zu einem Blogpost auf interlusion.dev. Beide Firmen sind erfunden, es wurde nichts geliefert, es ist nichts zu bezahlen."


def invoice(net: D, iban=IBAN):
    vat = (net * D("0.19")).quantize(D("0.01"))
    gross = net + vat
    seller = Party(
        name="Löffel & Blume Maschinenbau GmbH",
        vat_id="DE123456789",
        address_line_1="Musterweg 7",
        city="Musterstadt",
        post_code="12345",
        country_code="DE",
        contact=Contact(
            point="Buchhaltung",
            telephone="+49 000 000000",
            email="buchhaltung@loeffel-blume.example",
        ),
        electronic_address=Identifier(value="rechnung@loeffel-blume.example", scheme="EM"),
    )
    buyer = Party(
        name="Bau & Röhre GmbH",
        vat_id="DE987654321",
        address_line_1="Beispielallee 3",
        city="Beispielhausen",
        post_code="54321",
        country_code="DE",
        electronic_address=Identifier(value="eingang@bau-roehre.example", scheme="EM"),
    )
    return Invoice(
        specification_id=EN,
        number="2027-0001",
        issue_date=date(2027, 1, 4),
        type_code="380",
        currency_code="EUR",
        seller=seller,
        buyer=buyer,
        notes=(Note(text=NOTE),),
        delivery=Delivery(date=date(2027, 1, 4)),
        payment_terms="Zahlbar bis 18.01.2027 ohne Abzug",
        due_date=date(2027, 1, 18),
        payment_instructions=PaymentInstructions(
            means_code="58",
            credit_transfers=(CreditTransfer(account_id=iban, account_name=seller.name),),
        ),
        totals=Totals(
            line_net_total=net,
            total_without_vat=net,
            vat_total=vat,
            total_with_vat=gross,
            amount_due=gross,
        ),
        vat_breakdown=(
            VatBreakdown(taxable_amount=net, tax_amount=vat, category_code="S", rate=D("19")),
        ),
        lines=(
            InvoiceLine(
                id="1",
                item_name="Möhrenpresse M3",
                quantity=D(1),
                unit_code="H87",
                net_price=net,
                net_amount=net,
                vat_category_code="S",
                vat_rate=D("19"),
            ),
        ),
    )


def de(x):
    s = f"{x:,.2f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def page(net: D, iban=IBAN) -> str:
    vat = (net * D("0.19")).quantize(D("0.01"))
    gross = net + vat
    ib = " ".join(iban[i : i + 4] for i in range(0, len(iban), 4))
    return f"""
#set page(width: 110mm, height: 128mm, margin: (x: 9mm, y: 8mm), fill: white)
#set text(font: "Liberation Sans", size: 8.6pt, overhang: false, lang: "de", fill: rgb("#1d2126"))
#set document(title: "Testdatei: Rechnung 2027-0001 (Blogpost auf interlusion.dev)", author: "Löffel & Blume Maschinenbau GmbH (erfunden)", date: datetime(year: 2027, month: 1, day: 4))
#block(width: 100%, fill: rgb("#1d2126"), inset: (x: 3mm, y: 1.8mm), align(center, text(size: 9pt, weight: "bold", font: "Liberation Sans", fill: white, tracking: 0.6pt)[TESTDATEI · TEST FILE · NICHT BEZAHLEN]))
#grid(columns: (1fr, auto), align: (left, right),
  [#text(size: 11.5pt, weight: "bold")[Löffel & Blume] \\ Maschinenbau GmbH \\ Musterweg 7, 12345 Musterstadt],
  [USt-IdNr. \\ DE123456789])
#v(1.5mm) #line(length: 100%, stroke: 0.5pt + rgb("#9aa3ad")) #v(1.5mm)
Bau & Röhre GmbH \\ Beispielallee 3 \\ 54321 Beispielhausen
#v(3mm)
#text(size: 15pt, weight: "bold")[Rechnung 2027-0001]
#v(-1.5mm)
Rechnungs- und Lieferdatum: 04.01.2027
#v(2.5mm)
#table(columns: (1fr, auto, auto), stroke: none, inset: (x: 0pt, y: 3.4pt), align: (left, right, right), column-gutter: 5mm,
  table.hline(stroke: 0.5pt), [*Artikel*], [*Menge*], [*Betrag*], table.hline(stroke: 0.5pt),
  [Möhrenpresse M3], [1 Stück], [{de(net)} €], table.hline(stroke: 0.3pt + rgb("#9aa3ad")),
  [Netto], [], [{de(net)} €], [Umsatzsteuer 19 %], [], [{de(vat)} €], table.hline(stroke: 0.5pt),
)
#v(-1.5mm)
#grid(columns: (1fr, auto), text(size: 14pt, weight: "bold")[Zu zahlen], text(size: 14pt, weight: "bold")[{de(gross)} €])
#v(3mm)
Zahlbar bis 18.01.2027 ohne Abzug \\ IBAN {ib}
#v(1fr)
#text(size: 6.8pt, fill: rgb("#4a525c"))[Testdatei zu einem Blogpost auf interlusion.dev. Beide Firmen sind erfunden, es ist nichts zu bezahlen.]
"""


CARROT = """
#set page(width: 110mm, height: 128mm, margin: (x: 9mm, y: 8mm), fill: rgb("#f3ead3"))
#set text(font: "Libertinus Serif", size: 8.6pt, overhang: false, lang: "de", fill: rgb("#1d2126"))
#set document(title: "Testdatei: Rechnung 2027-0001 (Blogpost auf interlusion.dev)", author: "Löffel & Blume Maschinenbau GmbH (erfunden)", date: datetime(year: 2027, month: 1, day: 4))
#block(width: 100%, fill: rgb("#1d2126"), inset: (x: 3mm, y: 1.8mm), align(center, text(size: 9pt, weight: "bold", font: "Liberation Sans", fill: white, tracking: 0.6pt)[TESTDATEI · TEST FILE · NICHT BEZAHLEN]))
#v(1fr)
#align(center, image("carrot.svg", width: 74mm))
#v(9mm)
#align(center, text(size: 21pt, style: "italic")[Dies ist keine Rechnung.])
#v(1fr)
#align(center, text(size: 6.8pt, font: "Liberation Sans", fill: rgb("#4a525c"))[Testdatei zu einem Blogpost auf interlusion.dev. Beide Firmen sind erfunden, es ist nichts zu bezahlen.])
"""
P = {"1190": page(D("1000.00")), "11900": page(D("10000.00")), "keine": CARROT}
X = {"1190": D("1000.00"), "11900": D("10000.00")}


def main():
    pdfs = {}
    for k, src in P.items():
        Path(f"pages/{k}.typ").write_text(src)
        typst.compile(f"pages/{k}.typ", output=f"pages/{k}.pdf", pdf_standards="a-3b")
        typst.compile(f"pages/{k}.typ", output=f"pages/{k}.png", ppi=288)
        pdfs[k] = Path(f"pages/{k}.pdf").read_bytes()
    xml = {k: write_cii(invoice(n)) for k, n in X.items()}
    xml["iban"] = write_cii(invoice(D("1000.00"), IBAN2))
    good = xml["11900"].decode()
    # one cent too much in BT-112, the total with VAT, and nowhere else
    cent = good.replace("<ram:GrandTotalAmount>11900.00<", "<ram:GrandTotalAmount>11900.01<")
    assert cent != good
    xml["cent"] = cent.encode()
    for k, b in xml.items():
        Path(f"xml/{k}.xml").write_bytes(b)
    for p, b in pdfs.items():
        for x, d in xml.items():
            if x == "iban" and p != "1190":
                continue
            name = f"files/page-{p}_xml-{x}.pdf"
            try:
                out = embed(b, d)
                how = "haflinger"
            except InvoiceWriteError as e:
                print("Haflinger refuses", name, str(e)[:300])
                out = facturx.generate_from_binary(
                    b,
                    d,
                    flavor="factur-x",
                    level="en16931",
                    check_xsd=True,
                    check_schematron=False,
                    afrelationship="alternative",
                )
                how = "factur-x"
            Path(name).write_bytes(out)
            assert extract_xml(out) == d
            print(name, len(out), how)


main()

"""Generate 5 sample invoice PDFs for demo purposes."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path
import random
from datetime import date, timedelta

SUPPLIERS = [
    ("Acme Supply Co.", "acme@supply.com", "US-8821"),
    ("Northwind Traders", "bill@northwind.co", "NW-2234"),
    ("Globex Industries", "accounts@globex.io", "GX-0091"),
    ("Initech Systems", "ar@initech.com", "IN-5540"),
    ("Umbrella Corp.", "finance@umbrella.co", "UM-7712"),
]

OUT = Path(__file__).parent / "sample_invoices"
OUT.mkdir(exist_ok=True)

def make_invoice(idx: int, supplier: tuple):
    name, email, code = supplier
    path = OUT / f"invoice_{idx:03d}.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    w, h = A4

    # Header
    c.setFont("Helvetica-Bold", 22)
    c.drawString(50, h - 60, "INVOICE")
    c.setFont("Helvetica", 10)
    c.drawString(50, h - 80, f"From: {name}")
    c.drawString(50, h - 95, f"Email: {email}")

    # Invoice meta
    inv_no = f"{code}-{random.randint(1000, 9999)}"
    inv_date = (date.today() - timedelta(days=random.randint(1, 60))).isoformat()
    due = (date.today() + timedelta(days=random.randint(7, 30))).isoformat()

    c.drawRightString(w - 50, h - 60, f"Invoice #: {inv_no}")
    c.drawRightString(w - 50, h - 80, f"Date: {inv_date}")
    c.drawRightString(w - 50, h - 95, f"Due: {due}")

    # Bill to
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, h - 140, "Bill To:")
    c.setFont("Helvetica", 10)
    c.drawString(50, h - 155, "Customer Corp")
    c.drawString(50, h - 170, "123 Business Ave")

    # Line items
    y = h - 220
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Description")
    c.drawString(350, y, "Qty")
    c.drawString(410, y, "Unit Price")
    c.drawRightString(w - 50, y, "Amount")
    c.line(50, y - 4, w - 50, y - 4)

    items = [
        ("Professional services", random.randint(5, 40), random.choice([50, 75, 100, 120])),
        ("Software license", random.randint(1, 5), random.choice([200, 350, 500])),
    ]
    if random.random() > 0.5:
        items.append(("Consulting hours", random.randint(2, 10), 85))

    y -= 20
    subtotal = 0
    c.setFont("Helvetica", 10)
    for desc, qty, price in items:
        amt = qty * price
        subtotal += amt
        c.drawString(50, y, desc)
        c.drawString(350, y, str(qty))
        c.drawString(410, y, f"${price:.2f}")
        c.drawRightString(w - 50, y, f"${amt:.2f}")
        y -= 18

    # Totals
    y -= 20
    c.line(350, y + 10, w - 50, y + 10)
    tax = round(subtotal * 0.08, 2)
    total = subtotal + tax
    c.drawString(350, y, "Subtotal:")
    c.drawRightString(w - 50, y, f"${subtotal:.2f}")
    y -= 15
    c.drawString(350, y, "Tax (8%):")
    c.drawRightString(w - 50, y, f"${tax:.2f}")
    y -= 15
    c.setFont("Helvetica-Bold", 11)
    c.drawString(350, y, "Total:")
    c.drawRightString(w - 50, y, f"${total:.2f}")

    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, 60, "Thank you for your business.")
    c.save()
    return path, {
        "supplier": name,
        "invoice_no": inv_no,
        "date": inv_date,
        "due": due,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
    }

if __name__ == "__main__":
    random.seed(42)
    results = []
    for i in range(5):
        path, meta = make_invoice(i + 1, random.choice(SUPPLIERS))
        results.append((path.name, meta))
        print(f"  {path.name}: {meta['supplier']} — ${meta['total']:.2f}")
    print(f"\nGenerated {len(results)} invoices in {OUT}")

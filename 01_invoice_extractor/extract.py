"""
Invoice PDF → Excel extractor.

Demo portfolyo için: klasördeki tüm PDF'leri okur, regex + basit parsing ile
fatura alanlarını çıkarır ve tek bir Excel dosyasına yazar.

GERÇEK MÜŞTERİ İŞİNDE: bu pipeline'a Claude API eklenir — regex yerine LLM
ile field extraction (daha dayanıklı, her satıcı formatına uyar). Bu demoda
maliyeti $0 tutmak için saf parsing.

Çalıştırma:
    python extract.py ./sample_invoices ./output.xlsx
"""
import sys
import re
from pathlib import Path
from datetime import datetime

import pdfplumber
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


FIELD_PATTERNS = {
    "invoice_no": re.compile(r"Invoice\s*#:\s*([A-Z0-9\-]+)", re.IGNORECASE),
    "date": re.compile(r"Date:\s*(\d{4}-\d{2}-\d{2})"),
    "due_date": re.compile(r"Due:\s*(\d{4}-\d{2}-\d{2})"),
    "supplier": re.compile(r"From:\s*(.+?)\s+Date:"),
    "supplier_email": re.compile(r"Email:\s*(\S+@\S+)"),
    "subtotal": re.compile(r"Subtotal:\s*\$?([\d,]+\.\d{2})"),
    "tax": re.compile(r"Tax[^$]*\$?([\d,]+\.\d{2})"),
    "total": re.compile(r"Total:\s*\$?([\d,]+\.\d{2})"),
}


def extract_from_pdf(pdf_path: Path) -> dict:
    with pdfplumber.open(pdf_path) as pdf:
        text = "\n".join(p.extract_text() or "" for p in pdf.pages)

    record = {"source_file": pdf_path.name}
    for field, pattern in FIELD_PATTERNS.items():
        m = pattern.search(text)
        value = m.group(1).strip() if m else None
        if field in ("subtotal", "tax", "total") and value:
            value = float(value.replace(",", ""))
        record[field] = value
    return record


def write_excel(records: list[dict], out_path: Path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Invoices"

    headers = ["Source File", "Supplier", "Supplier Email", "Invoice No",
               "Date", "Due Date", "Subtotal", "Tax", "Total"]
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="2F5496")

    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    key_order = ["source_file", "supplier", "supplier_email", "invoice_no",
                 "date", "due_date", "subtotal", "tax", "total"]

    for row_idx, record in enumerate(records, start=2):
        for col_idx, key in enumerate(key_order, start=1):
            ws.cell(row=row_idx, column=col_idx, value=record.get(key))

    # Totals row
    total_row = len(records) + 2
    ws.cell(row=total_row, column=1, value="TOTAL").font = Font(bold=True)
    for col_letter, key in (("G", "subtotal"), ("H", "tax"), ("I", "total")):
        col_range = f"{col_letter}2:{col_letter}{total_row - 1}"
        ws[f"{col_letter}{total_row}"] = f"=SUM({col_range})"
        ws[f"{col_letter}{total_row}"].font = Font(bold=True)

    # Column widths
    widths = [24, 22, 22, 16, 12, 12, 12, 10, 12]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # Currency format
    for col in ("G", "H", "I"):
        for row in range(2, total_row + 1):
            ws[f"{col}{row}"].number_format = '"$"#,##0.00'

    ws.freeze_panes = "A2"
    wb.save(out_path)


def main():
    if len(sys.argv) < 3:
        print("Usage: python extract.py <input_dir> <output.xlsx>")
        sys.exit(1)

    in_dir = Path(sys.argv[1])
    out_path = Path(sys.argv[2])

    pdfs = sorted(in_dir.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found in {in_dir}")
        sys.exit(1)

    print(f"Processing {len(pdfs)} invoices...")
    start = datetime.now()
    records = []
    for pdf in pdfs:
        rec = extract_from_pdf(pdf)
        records.append(rec)
        print(f"  ✓ {pdf.name} → {rec.get('supplier', '?')} | ${rec.get('total', '?')}")

    write_excel(records, out_path)
    elapsed = (datetime.now() - start).total_seconds()
    print(f"\n✓ Wrote {len(records)} rows to {out_path} in {elapsed:.2f}s")


if __name__ == "__main__":
    main()

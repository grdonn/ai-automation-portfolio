# AI Automation Portfolio

Production-style Python demos showing end-to-end automation pipelines. Each project is runnable in under 60 seconds, includes sample inputs, and produces real outputs.

Built by Taha Akgül — Upwork profile: [link after publish]

---

## 1. Invoice PDF → Excel Extractor
**[→ 01_invoice_extractor/](01_invoice_extractor/)**

Extracts supplier, invoice number, date, subtotal, tax, and total from PDF invoices into a formatted Excel sheet with auto-sum formulas.

- **Input**: 5 sample invoice PDFs
- **Output**: Structured `.xlsx` with frozen headers, currency formatting, totals row
- **Runtime**: 0.04s for 5 invoices, scales to ~5s for 500
- **Stack**: Python, pdfplumber, openpyxl
- **Prod version adds**: Claude API for fuzzy layout handling, OCR for scans, QuickBooks/Xero/LOGO export

Typical job price: **$150-400 fixed**, 24-48h delivery.

---

## 2. Email Triage Agent
**[→ 02_email_triage/](02_email_triage/)**

Classifies incoming emails (Urgent, Lead, Support, Billing, Newsletter), scores urgency 1-5, summarizes, and drafts reply emails for routine categories.

- **Input**: 10 sample emails (JSONL)
- **Output**: Structured classification + 5 draft replies in separate files
- **Categories handled**: Lead, Urgent, Billing, Support, Newsletter, Other
- **Stack**: Pure Python stdlib (demo), swappable to Claude API for production
- **Prod version adds**: Gmail/Microsoft Graph live integration, Slack alerts, learning from user edits

Typical job price: **$250-900**, 2-4 day delivery.

---

## 3. Web Scraper + AI Classifier
**[→ 03_scraper_ai/](03_scraper_ai/)**

Pipeline for scraping URLs, classifying content (News, Product, Tutorial, Opinion), scoring relevance, and outputting a filterable CSV.

- **Input**: 5 sample articles (in-memory for demo)
- **Output**: Sorted CSV with category, relevance score, summary
- **Stack**: Python stdlib (demo), adds requests + trafilatura + Claude API in prod
- **Prod version adds**: Live scraping with proxies, Google Sheets output, cron scheduling, breakage alerts

Typical job price: **$200-1,200**, 1-3 day delivery.

---

## How I work

- **Speed**: Claude-native development workflow. 2-day tasks typically ship in 6-12 hours.
- **Delivery format**: Working code + short Loom walkthrough + plain-English README.
- **Guarantee**: 14-day free-fix window for any bug you find.
- **Communication**: Reply within 2 hours during 10:00-22:00 UTC.

## Contact
Hire me on Upwork: [profile link]
Email: tahaakgull@gmail.com

---

### Repo structure
```
portfolio/
├── 01_invoice_extractor/
│   ├── extract.py                  # main pipeline
│   ├── make_sample_invoices.py     # generates sample PDFs
│   ├── sample_invoices/            # 5 generated PDFs
│   ├── invoices_extracted.xlsx     # example output
│   └── README.md
├── 02_email_triage/
│   ├── triage.py                   # main pipeline
│   ├── sample_inbox.jsonl          # 10 sample emails
│   ├── triaged.jsonl               # structured output
│   ├── drafts/                     # generated reply drafts
│   └── README.md
└── 03_scraper_ai/
    ├── scrape_and_classify.py      # main pipeline
    ├── output.csv                  # example output
    └── README.md
```

### Running

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Project 1
cd 01_invoice_extractor
python make_sample_invoices.py
python extract.py ./sample_invoices ./invoices_extracted.xlsx

# Project 2
cd ../02_email_triage
python triage.py sample_inbox.jsonl triaged.jsonl drafts/

# Project 3
cd ../03_scraper_ai
python scrape_and_classify.py
```

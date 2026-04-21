# Web Scraper + AI Classifier

**Portfolyo gösterimi.** URL listesini çeker, ana içeriği çıkarır, AI ile kategorize eder, alakalılık puanı verir ve CSV'ye yazar.

Tipik kullanım: rakip takibi, içerik küratörlüğü, haber bülteni otomasyonu, fiyat/ürün izleme.

## Sonuç (5 örnek makale)

| Rel | Category | Title |
|-----|----------|-------|
| 4 | Tutorial | How to build a RAG pipeline in 30 minutes |
| 3 | AI News | Anthropic launches Claude 5 with agentic capabilities |
| 2 | AI News | OpenAI releases GPT-5 with 10x longer context |
| 1 | Product Launch | Introducing Acme Analytics 3.0 |
| 1 | Opinion | Why most AI startups will fail in 2026 |

Çıktı: [output.csv](output.csv)

## Üretim sürümünde pipeline

```
1000 URL listesi (Google Sheet / TXT)
    ↓
[HTTP fetcher]       requests + retry + user-agent rotation
    ↓
[Content extractor]  trafilatura (boilerplate yok)
    ↓
[Claude classifier]  kategori + alakalılık + 20-kelime özet
    ↓
[Dedup + rank]       benzer içerik birleştir, skora göre sırala
    ↓
[Çıktı]              Google Sheets / Airtable / Notion / Slack özeti
    ↓
[Cron]               günde 1 kez, 08:00 UTC
```

## Demo vs. Üretim
- Demo saf Python, 0 maliyet, 0 bağımlılık — pipeline'ı gösterir
- Üretim: `requests`, `trafilatura`, `anthropic` SDK, `gspread`, `schedule`
- Üretim maliyeti: 1000 makale/gün = ~$0.80 (Claude Haiku), hosting ücretsiz (cron + Railway free tier)

## Çalıştırma
```bash
python scrape_and_classify.py
```

## Tipik proje fiyatı
- **Tek seferlik scrape + raporlama:** $200-400, 1-2 gün
- **Günlük otomatik rapor (bülten):** $600-1200 kurulum + $100-200/ay
- **Tam dashboard (admin paneli + tarih filtreleme + sahiplikler):** $1500-3500

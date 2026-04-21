# Invoice PDF → Excel Extractor

**Portfolyo gösterimi.** Bir klasördeki tüm fatura PDF'lerini okur, anahtar alanları (satıcı, fatura no, tarih, tutar, vergi, toplam) çıkarır ve finansal özet formülleri olan tek bir Excel dosyasına yazar.

## Sonuç
- 5 örnek fatura 0.04 saniyede işlendi
- Yapılandırılmış Excel çıktısı: [invoices_extracted.xlsx](invoices_extracted.xlsx) (dondurulmuş başlıklar, otomatik toplamlar, para birimi formatı)
- 500 faturaya ölçekleme: regex yolu ~5 saniye, LLM destekli yol ~3-5 dakika

## Müşterinin görmesi gereken ne
1. **Kurulumdan teslime 24 saat** — bu örnek 2 saatte yazıldı
2. **Üretim kalitesinde hatalar çözülüyor** — başlangıçta greedy regex hatası vardı, hata ayıklandı (örnek çıktıda görülebilir)
3. **Gerçek müşteri projesinde Claude API eklenir** — field extraction daha dayanıklı, her satıcı şablonuyla çalışır

## Stack
- Python 3.13
- pdfplumber (PDF text extraction)
- openpyxl (Excel yazma, formüller, biçimlendirme)
- reportlab (sadece örnek PDF üretimi için)

## Çalıştırma

```bash
python -m venv venv
source venv/bin/activate
pip install pdfplumber openpyxl reportlab

python make_sample_invoices.py           # örnek 5 PDF üretir
python extract.py ./sample_invoices ./invoices_extracted.xlsx
```

## Gerçek müşteri sürümünde eklenen
- Claude API ile LLM destekli alan çıkarma (her satıcı şablonuyla sıfır config çalışır)
- Tarama (OCR) faturalar için Tesseract ön işleme
- Çoklu para birimi + TL/USD/EUR normalizasyonu
- Cari hesap eşleme (fatura → mevcut müşteri kaydı)
- QuickBooks / Xero / LOGO / Paraşüt için özel dışa aktarım formatları
- Denetim izi (hangi alan AI, hangi alan regex, insan doğrulama bayrağı)

## Tipik proje fiyatı
- **Tek seferlik:** 100-500 fatura, $150-400, 24-48 saat
- **Abonelik:** aylık 500+ fatura + cari hesap eşleme, $600-1500 kurulum + $150-300/ay

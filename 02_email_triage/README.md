# Email Triage Agent

**Portfolyo gösterimi.** Gelen e-postaları kategorize eder, aciliyet puanlar, özetler ve rutinler için taslak cevap üretir.

## Sonuç (10 örnek e-posta)
- 3 Lead (satış fırsatı)
- 2 Urgent (kritik, elle bakılması gerek)
- 1 Billing, 1 Support (taslak cevap hazırlandı)
- 2 Newsletter + 1 Other (cevap gerekmiyor)
- **5 taslak cevap** [drafts/](drafts/) klasöründe hazır, tek tıkla gönderilebilir

## Pipeline
```
Gelen kutusu (Gmail / IMAP / JSONL)
    ↓
[Sınıflandırıcı]  — kategori + aciliyet (1-5)
    ↓
[Özetleyici]      — tek cümle, 15 kelime
    ↓
[Taslak üretici]  — kategoriye özel kişiselleştirilmiş cevap
    ↓
Yapılandırılmış çıktı (JSONL) + Taslaklar (txt veya Gmail draft API)
```

## Demo vs. Üretim
| Özellik | Demo (bu kod) | Üretim (gerçek proje) |
|---|---|---|
| Sınıflandırma | Kural bazlı (anahtar kelime) | Claude Haiku API |
| Özetleme | Cümle bölme | Claude, 15 kelime hedefi |
| Taslak cevap | Şablon doldur | Claude, geçmiş mesajlara bakar, tonu eşleştirir |
| Doğruluk | ~%75 | ~%95+ |
| Maliyet/1000 mail | $0 | ~$0.40 (Haiku fiyatları) |

Demo kasıtlı olarak API'siz — pipeline'ı bedava göstermek için. Claude API 5 satır değişiklikle entegre.

## Çalıştırma

```bash
python -m venv venv && source venv/bin/activate
# sadece standart kütüphane, ek paket gerektirmiyor

python triage.py sample_inbox.jsonl triaged.jsonl drafts/
```

## Gerçek müşteri sürümünde eklenen
- Gmail API / Microsoft Graph canlı entegrasyon (her 5 dakikada otomatik çalışır)
- Slack bildirim (Urgent kategori = Slack DM)
- Gmail label/filter otomatik uygulama
- Veritabanı (her triyaj kaydı — sonradan analiz için)
- Çoklu dil desteği (Türkçe, İngilizce, İspanyolca)
- Eğitim modu: kullanıcı taslakları düzenler, sistem ton öğrenir
- 2FA / OAuth akışı

## Tipik proje fiyatı
- **Tek seferlik demo:** $250-400, 24 saat
- **Kurulum + 30 gün destek:** $500-900
- **Abonelik (canlı, aylık iyileştirme):** $800 kurulum + $200/ay

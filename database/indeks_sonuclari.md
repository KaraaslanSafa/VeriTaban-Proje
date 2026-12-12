# İndeks performans karşılaştırması

Ölçüm tarihi: 12.12.2026 23:58. Veri: 500.000 rezervasyon, 200.000 misafir, 500.000 ödeme, 500.000 işlem logu (rastgele üretilmiş geçici veri).
Her sorgu 5 kez çalıştırıldı, ortanca süre alındı. İndeksler schema.sql'deki indekslerle aynıdır.

| Sorgu | Açıklama | İndeks | İndekssiz (ms) | İndeksli (ms) | Hızlanma | Plan (önce) | Plan (sonra) |
|---|---|---|---:|---:|---:|---|---|
| S1 | Girişte e-posta ile misafir bulma | `uq_misafir_eposta` | 424.6 | 0.10 | 4225x | ALL, anahtar: yok, ~199.364 satır | const, anahtar: uq_misafir_eposta, ~1 satır |
| S2 | Bir odanın tarih çakışması kontrolü (trigger / boş oda sorgusu) | `idx_rez_oda_tarih` | 332.4 | 0.42 | 789x | ALL, anahtar: yok, ~499.198 satır | range, anahtar: idx_rez_oda_tarih, ~1.218 satır |
| S3 | Bir ayın rezervasyonları (aylık rapor) | `idx_rez_tarih` | 250.0 | 2.43 | 103x | ALL, anahtar: yok, ~499.198 satır | range, anahtar: idx_rez_tarih (kapsayan: tabloya gidilmedi), ~24.952 satır |
| S4 | Duruma göre rezervasyon listesi (beklemede, ~%5) | `idx_rez_durum` | 246.2 | 4.21 | 58x | ALL, anahtar: yok, ~499.198 satır | ref, anahtar: idx_rez_durum (kapsayan: tabloya gidilmedi), ~46.968 satır |
| S5 | Aylık gelir toplamı (Odeme.tarih) | `idx_odeme_tarih` | 280.9 | 93.55 | 3x | ALL, anahtar: yok, ~499.365 satır | range, anahtar: idx_odeme_tarih, ~24.972 satır |
| S6 | Bir kaydın işlem geçmişi (IslemLog) | `idx_log_tablo_kayit` | 210.7 | 0.58 | 363x | ALL, anahtar: yok, ~498.251 satır | ref, anahtar: idx_log_tablo_kayit, ~1 satır |
| S5b | S5 ile aynı sorgu, kapsayan indeks (tarih, tutar) varken | `idx_odeme_tarih_tutar` | 280.9 | 3.11 | 90x | ALL, anahtar: yok, ~499.365 satır | range, anahtar: idx_odeme_tarih_tutar (kapsayan: tabloya gidilmedi), ~26.300 satır |

## İndeks oluşturma süreleri

| İndeks | Tablo | Süre (ms) |
|---|---|---:|
| UNIQUE INDEX uq_misafir_eposta | misafir_test | 1315 |
| INDEX idx_rez_oda_tarih | rez_test | 2319 |
| INDEX idx_rez_tarih | rez_test | 1920 |
| INDEX idx_rez_durum | rez_test | 1577 |
| INDEX idx_odeme_tarih | odeme_test | 1582 |
| INDEX idx_log_tablo_kayit | log_test | 3901 |

`type = ALL` tablonun tamamının okunduğunu (full table scan), `ref`/`range` indeksin kullanıldığını gösterir.

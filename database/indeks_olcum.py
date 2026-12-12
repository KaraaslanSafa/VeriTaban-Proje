"""İndeks performans ölçümü (rapordaki "indeksli / indekssiz süre karşılaştırması" için).

Gerçek veritabanına (otel_db) DOKUNMAZ. Ayrı bir geçici veritabanı (otel_indeks_test) kurar,
büyük miktarda rastgele veri üretir, sorguları önce indekssiz, sonra indeksli ölçer ve
iş bitince geçici veritabanını siler. Sonuçları ekrana ve database/indeks_sonuclari.md
dosyasına yazar.

Çalıştırma (proje ana klasöründe):   python database/indeks_olcum.py
Süre: yaklaşık 1-3 dakika. Disk: birkaç yüz MB (iş bitince silinir).
"""
import os
import statistics
import sys
import time
from datetime import datetime

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KLASOR, "..", "backend"))

import mysql.connector  # noqa: E402
from config import Config  # noqa: E402

TEST_DB = "otel_indeks_test"
N_REZERVASYON = 500_000
N_MISAFIR = 200_000
N_ODEME = 500_000
N_LOG = 500_000
TEKRAR = 5  # her sorgu kaç kez ölçülsün (ortanca alınır)

TABLOLAR = {
    "misafir_test": """CREATE TABLE misafir_test (
        misafir_id INT AUTO_INCREMENT PRIMARY KEY, ad VARCHAR(50) NOT NULL, soyad VARCHAR(50) NOT NULL,
        eposta VARCHAR(100) NOT NULL) ENGINE=InnoDB""",
    "rez_test": """CREATE TABLE rez_test (
        rezervasyon_id INT AUTO_INCREMENT PRIMARY KEY, misafir_id INT NOT NULL, oda_id INT NOT NULL,
        giris_tarihi DATE NOT NULL, cikis_tarihi DATE NOT NULL, kisi_sayisi TINYINT NOT NULL,
        durum ENUM('beklemede','onayli','iptal','tamamlandi') NOT NULL) ENGINE=InnoDB""",
    "odeme_test": """CREATE TABLE odeme_test (
        odeme_id INT AUTO_INCREMENT PRIMARY KEY, konaklama_id INT NOT NULL, tutar DECIMAL(10,2) NOT NULL,
        odeme_turu ENUM('nakit','kart') NOT NULL, tarih DATETIME NOT NULL) ENGINE=InnoDB""",
    "log_test": """CREATE TABLE log_test (
        log_id BIGINT AUTO_INCREMENT PRIMARY KEY, tablo_adi VARCHAR(30) NOT NULL, islem_turu VARCHAR(10) NOT NULL,
        kayit_id INT NOT NULL, islem_zamani DATETIME NOT NULL) ENGINE=InnoDB""",
}


def seq(n, sutunlar):
    """1..n satırlık, her satırda ayrı RAND() değerleri olan türetilmiş tablo."""
    rastgele = ", ".join(f"RAND() r{i}" for i in range(1, sutunlar + 1))
    return (f"(WITH RECURSIVE s(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM s WHERE n < {n}) "
            f"SELECT n, {rastgele} FROM s LIMIT {n}) x")  # LIMIT: türetilmiş tablonun birleştirilmesini önler, RAND() satır başına bir kez hesaplanır


VERI = {
    "misafir_test": f"""INSERT INTO misafir_test (ad, soyad, eposta)
        SELECT CONCAT('Ad', n), CONCAT('Soyad', n), CONCAT('kullanici', n, '@mail.com') FROM {seq(N_MISAFIR, 1)}""",
    "rez_test": f"""INSERT INTO rez_test (misafir_id, oda_id, giris_tarihi, cikis_tarihi, kisi_sayisi, durum)
        SELECT 1 + FLOOR(r1 * {N_MISAFIR}), 1 + FLOOR(r2 * 200),
               DATE_ADD('2024-01-01', INTERVAL FLOOR(r3 * 1095) DAY),
               DATE_ADD('2024-01-01', INTERVAL FLOOR(r3 * 1095) + 1 + FLOOR(r4 * 7) DAY),
               1 + FLOOR(r5 * 4),
               CASE WHEN r6 < 0.05 THEN 'beklemede' WHEN r6 < 0.45 THEN 'onayli'
                    WHEN r6 < 0.55 THEN 'iptal' ELSE 'tamamlandi' END
          FROM {seq(N_REZERVASYON, 6)}""",
    "odeme_test": f"""INSERT INTO odeme_test (konaklama_id, tutar, odeme_turu, tarih)
        SELECT 1 + FLOOR(r1 * 400000), ROUND(100 + r2 * 9900, 2), IF(r3 < 0.5, 'nakit', 'kart'),
               DATE_ADD('2024-01-01 00:00:00', INTERVAL FLOOR(r4 * 1095 * 86400) SECOND)
          FROM {seq(N_ODEME, 4)}""",
    "log_test": f"""INSERT INTO log_test (tablo_adi, islem_turu, kayit_id, islem_zamani)
        SELECT IF(r1 < 0.5, 'Rezervasyon', 'Odeme'), ELT(1 + FLOOR(r2 * 3), 'INSERT', 'UPDATE', 'DELETE'),
               1 + FLOOR(r3 * 500000), DATE_ADD('2024-01-01 00:00:00', INTERVAL FLOOR(r4 * 1095 * 86400) SECOND)
          FROM {seq(N_LOG, 4)}""",
}

# Gerçek şemadaki indekslerin aynıları (schema.sql).
INDEKSLER = {
    "misafir_test": ["CREATE UNIQUE INDEX uq_misafir_eposta ON misafir_test (eposta)"],
    "rez_test": [
        "CREATE INDEX idx_rez_oda_tarih ON rez_test (oda_id, giris_tarihi, cikis_tarihi)",
        "CREATE INDEX idx_rez_tarih ON rez_test (giris_tarihi, cikis_tarihi)",
        "CREATE INDEX idx_rez_durum ON rez_test (durum)",
    ],
    "odeme_test": ["CREATE INDEX idx_odeme_tarih ON odeme_test (tarih)"],
    "log_test": ["CREATE INDEX idx_log_tablo_kayit ON log_test (tablo_adi, kayit_id)"],
}

SORGULAR = [
    ("S1", "Girişte e-posta ile misafir bulma", "misafir_test",
     "SELECT * FROM misafir_test WHERE eposta = 'kullanici123456@mail.com'", "uq_misafir_eposta"),
    ("S2", "Bir odanın tarih çakışması kontrolü (trigger / boş oda sorgusu)", "rez_test",
     "SELECT COUNT(*) FROM rez_test WHERE oda_id = 57 AND durum IN ('beklemede','onayli') "
     "AND giris_tarihi < '2025-07-10' AND cikis_tarihi > '2025-07-05'", "idx_rez_oda_tarih"),
    ("S3", "Bir ayın rezervasyonları (aylık rapor)", "rez_test",
     "SELECT COUNT(*) FROM rez_test WHERE giris_tarihi >= '2025-06-01' AND giris_tarihi < '2025-07-01'",
     "idx_rez_tarih"),
    ("S4", "Duruma göre rezervasyon listesi (beklemede, ~%5)", "rez_test",
     "SELECT COUNT(*) FROM rez_test WHERE durum = 'beklemede'", "idx_rez_durum"),
    ("S5", "Aylık gelir toplamı (Odeme.tarih)", "odeme_test",
     "SELECT SUM(tutar) FROM odeme_test WHERE tarih >= '2025-06-01' AND tarih < '2025-07-01'", "idx_odeme_tarih"),
    ("S6", "Bir kaydın işlem geçmişi (IslemLog)", "log_test",
     "SELECT * FROM log_test WHERE tablo_adi = 'Rezervasyon' AND kayit_id = 123456", "idx_log_tablo_kayit"),
]


def sayi(n):
    """Binlik ayraç olarak nokta: 500000 -> 500.000"""
    return f"{n:,}".replace(",", ".")


def olc(imlec, sql):
    imlec.execute(sql)
    imlec.fetchall()  # ısınma turu, ölçülmez
    sureler = []
    for _ in range(TEKRAR):
        t = time.perf_counter()
        imlec.execute(sql)
        imlec.fetchall()
        sureler.append((time.perf_counter() - t) * 1000)
    return statistics.median(sureler)


def plan(imlec, sql):
    imlec.execute("EXPLAIN " + sql)
    s = imlec.fetchall()[0]
    anahtar = s.get("key") or "yok"
    if "Using index" in (s.get("Extra") or "") and "Using index condition" not in (s.get("Extra") or ""):
        anahtar += " (kapsayan: tabloya gidilmedi)"
    return s.get("type") or "-", anahtar, s.get("rows") or 0


def main():
    print("Bu betik geçici bir veritabanı (" + TEST_DB + ") kurar, ~" + sayi(N_REZERVASYON)
          + " satırlık test verisi üretir ve işin sonunda siler. Gerçek verinize dokunmaz.")
    if input("Devam etmek için EVET yazın: ").strip() != "EVET":
        print("Vazgeçildi.")
        return

    baglanti = mysql.connector.connect(host=Config.DB_HOST, port=Config.DB_PORT, user=Config.DB_USER,
                                       password=Config.DB_PASSWORD, charset="utf8mb4", autocommit=True)
    imlec = baglanti.cursor(dictionary=True)
    sonuclar, olusturma = [], []
    try:
        imlec.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
        imlec.execute(f"CREATE DATABASE {TEST_DB} CHARACTER SET utf8mb4")
        imlec.execute(f"USE {TEST_DB}")
        imlec.execute("SET SESSION cte_max_recursion_depth = 2000000")

        for ad, ddl in TABLOLAR.items():
            imlec.execute(ddl)
        for ad, sql in VERI.items():
            t = time.perf_counter()
            imlec.execute(sql)
            imlec.execute(f"SELECT COUNT(*) AS n FROM {ad}")
            print(f"  {ad}: {sayi(imlec.fetchone()['n'])} satır üretildi ({time.perf_counter() - t:.1f} sn)")

        print("\n1) İNDEKSSİZ ölçüm (yalnızca birincil anahtar var)...")
        once = {}
        for kod, aciklama, tablo, sql, _ in SORGULAR:
            once[kod] = (olc(imlec, sql), plan(imlec, sql))
            print(f"  {kod}: {once[kod][0]:.1f} ms")

        print("\n2) İNDEKSLER oluşturuluyor...")
        for tablo, komutlar in INDEKSLER.items():
            for k in komutlar:
                t = time.perf_counter()
                imlec.execute(k)
                sure = (time.perf_counter() - t) * 1000
                olusturma.append((k.split(" ON ")[0].replace("CREATE ", ""), tablo, sure))
                print(f"  {k.split(' ON ')[0]}: {sure:.0f} ms")
            imlec.execute(f"ANALYZE TABLE {tablo}")
            imlec.fetchall()

        print("\n3) İNDEKSLİ ölçüm...")
        for kod, aciklama, tablo, sql, indeks in SORGULAR:
            sonra = (olc(imlec, sql), plan(imlec, sql))
            sonuclar.append((kod, aciklama, indeks, once[kod], sonra))
            print(f"  {kod}: {sonra[0]:.2f} ms")

        print("\n4) EK DENEY: S5 için kapsayan (covering) indeks (tarih, tutar)...")
        imlec.execute("CREATE INDEX idx_odeme_tarih_tutar ON odeme_test (tarih, tutar)")
        imlec.execute("ANALYZE TABLE odeme_test")
        imlec.fetchall()
        s5 = [x for x in SORGULAR if x[0] == "S5"][0]
        ek = (olc(imlec, s5[3]), plan(imlec, s5[3]))
        sonuclar.append(("S5b", "S5 ile aynı sorgu, kapsayan indeks (tarih, tutar) varken", "idx_odeme_tarih_tutar",
                         once["S5"], ek))
        print(f"  S5b: {ek[0]:.2f} ms")
    finally:
        imlec.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
        baglanti.close()
        print("\nGeçici veritabanı silindi.")

    yaz(sonuclar, olusturma)


def yaz(sonuclar, olusturma):
    satirlar = [
        "# İndeks performans karşılaştırması", "",
        f"Ölçüm tarihi: {datetime.now():%d.%m.%Y %H:%M}. Veri: {sayi(N_REZERVASYON)} rezervasyon, {sayi(N_MISAFIR)} misafir, "
        f"{sayi(N_ODEME)} ödeme, {sayi(N_LOG)} işlem logu (rastgele üretilmiş geçici veri).",
        f"Her sorgu {TEKRAR} kez çalıştırıldı, ortanca süre alındı. İndeksler schema.sql'deki indekslerle aynıdır.", "",
        "| Sorgu | Açıklama | İndeks | İndekssiz (ms) | İndeksli (ms) | Hızlanma | Plan (önce) | Plan (sonra) |",
        "|---|---|---|---:|---:|---:|---|---|",
    ]
    for kod, aciklama, indeks, once, sonra in sonuclar:
        (m1, (t1, k1, r1)), (m2, (t2, k2, r2)) = once, sonra
        hiz = m1 / m2 if m2 > 0 else float("inf")
        satirlar.append(f"| {kod} | {aciklama} | `{indeks}` | {m1:.1f} | {m2:.2f} | {hiz:.0f}x | "
                        f"{t1}, anahtar: {k1}, ~{sayi(r1)} satır | {t2}, anahtar: {k2}, ~{sayi(r2)} satır |")
    satirlar += ["", "## İndeks oluşturma süreleri", "", "| İndeks | Tablo | Süre (ms) |", "|---|---|---:|"]
    for ad, tablo, sure in olusturma:
        satirlar.append(f"| {ad} | {tablo} | {sure:.0f} |")
    satirlar += ["", "`type = ALL` tablonun tamamının okunduğunu (full table scan), `ref`/`range` indeksin kullanıldığını gösterir."]
    yol = os.path.join(KLASOR, "indeks_sonuclari.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(satirlar) + "\n")
    print("\n" + "\n".join(satirlar))
    print("\nSonuçlar kaydedildi: " + yol)


if __name__ == "__main__":
    main()

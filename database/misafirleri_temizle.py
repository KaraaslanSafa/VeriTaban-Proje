"""Tüm misafirleri ve onlara bağlı kayıtları siler (rezervasyon, konaklama, ödeme, hizmet, temizlik, log).

Korunanlar: oda tipleri, odalar, sezon fiyatları, ek hizmetler, personel ve personel giriş hesapları.
Odalar 'bos' durumuna döner (bakımdakiler hariç).

Kullanım (proje kök klasöründen):
    python database/misafirleri_temizle.py

Seed verisini geri istersen: python database/seed_data.py --reset
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))
from database import baglanti_al  # noqa: E402

# Dış anahtar sırasına göre: önce bağlı kayıtlar, en son Misafir
ADIMLAR = [
    ("Ödemeler", "DELETE FROM Odeme"),
    ("Konaklama hizmetleri", "DELETE FROM KonaklamaHizmeti"),
    ("Temizlik kayıtları", "DELETE FROM TemizlikKaydi"),
    ("Konaklamalar", "DELETE FROM Konaklama"),
    ("Rezervasyonlar", "DELETE FROM Rezervasyon"),
    ("Misafir giriş hesapları", "DELETE FROM Kullanici WHERE rol = 'misafir'"),
    ("Misafirler", "DELETE FROM Misafir"),
    ("İşlem logları", "DELETE FROM IslemLog"),  # silmeler log trigger'ını tetiklediği için en sonda
    ("Oda durumları", "UPDATE Oda SET durum = 'bos' WHERE durum IN ('dolu', 'temizlikte')"),
]


def main():
    print("Bu işlem TÜM misafirleri, rezervasyonları, konaklamaları ve ödemeleri siler.")
    print("Personel, odalar, fiyatlar ve hizmet kataloğu korunur.")
    if input("Devam etmek için EVET yazın: ").strip() != "EVET":
        print("Vazgeçildi, hiçbir şey silinmedi.")
        return
    baglanti = baglanti_al()
    try:
        imlec = baglanti.cursor()
        baglanti.start_transaction()
        for ad, sql in ADIMLAR:
            imlec.execute(sql)
            print(f"  {ad}: {imlec.rowcount} kayıt")
        baglanti.commit()
        print("Tamam. Misafir listesi artık boş; yeni kayıtlar burada görünecek.")
    except Exception as hata:
        baglanti.rollback()
        print("HATA, hiçbir şey silinmedi (geri alındı):", hata)
        raise
    finally:
        baglanti.close()


if __name__ == "__main__":
    main()

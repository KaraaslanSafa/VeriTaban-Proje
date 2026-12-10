"""Misafir kaydı: Misafir ve Kullanici satırları tek transaction içinde eklenir."""
import mysql.connector

from database import baglanti_al
from repositories.base_repository import BaseRepository
from utils.hatalar import CakismaHatasi


def cakisma_mesaji(hata_metni):
    """MySQL 'Duplicate entry ... for key ...' hatasından kullanıcıya uygun mesaj üretir."""
    metin = hata_metni.lower()
    if "tc_pasaport_no" in metin:
        return "Bu TC/pasaport numarası zaten kayıtlı."
    if "eposta" in metin or "kullanici_adi" in metin:
        return "Bu e-posta adresi zaten kayıtlı."
    return "Bu bilgilerle bir kayıt zaten var."


class KayitRepository(BaseRepository):
    def kayit_ol(self, ad, soyad, tc_pasaport_no, telefon, eposta, dogum_tarihi, sifre_hash):
        """Misafiri ve giriş hesabını ekler. (misafir_id, kullanici_id) döndürür.
        İkinci ekleme başarısız olursa birincisi de geri alınır (ROLLBACK)."""
        baglanti = baglanti_al()
        try:
            imlec = baglanti.cursor()
            baglanti.start_transaction()
            try:
                imlec.execute(
                    "INSERT INTO Misafir (ad, soyad, tc_pasaport_no, telefon, eposta, dogum_tarihi) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (ad, soyad, tc_pasaport_no, telefon, eposta, dogum_tarihi))
                misafir_id = imlec.lastrowid
                imlec.execute(
                    "INSERT INTO Kullanici (kullanici_adi, sifre_hash, rol, misafir_id) "
                    "VALUES (%s, %s, 'misafir', %s)",
                    (eposta, sifre_hash, misafir_id))
                kullanici_id = imlec.lastrowid
                baglanti.commit()
            except mysql.connector.IntegrityError as hata:
                baglanti.rollback()
                if hata.errno == 1062:  # tekrarlanan benzersiz değer
                    raise CakismaHatasi(cakisma_mesaji(str(hata)))
                raise
            except Exception:
                baglanti.rollback()
                raise
            return misafir_id, kullanici_id
        finally:
            baglanti.close()

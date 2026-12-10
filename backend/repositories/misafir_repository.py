"""Misafir tablosuna erişim."""
import mysql.connector

from models.misafir import Misafir
from repositories.base_repository import BaseRepository
from repositories.kayit_repository import cakisma_mesaji
from utils.hatalar import CakismaHatasi


def _like_deseni(metin):
    """Kullanıcının yazdığı metindeki % ve _ karakterlerini sıradan karakter yapar."""
    kacisli = metin.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return "%" + kacisli + "%"


class MisafirRepository(BaseRepository):
    def bul_id(self, misafir_id):
        satir = self._bir("SELECT * FROM Misafir WHERE misafir_id = %s", (misafir_id,))
        return Misafir.satirdan(satir) if satir else None

    def ara(self, aranan=None, limit=50, offset=0):
        """Ad-soyad, e-posta, TC/pasaport ya da telefona göre arar (boşsa hepsini listeler).
        (toplam_kayit, liste) döndürür."""
        nerede, parametreler = "", []
        if aranan:
            desen = _like_deseni(aranan)
            nerede = (" WHERE CONCAT(ad, ' ', soyad) LIKE %s OR eposta LIKE %s "
                      "OR tc_pasaport_no LIKE %s OR telefon LIKE %s")
            parametreler = [desen, desen, desen, desen]

        toplam = self._bir("SELECT COUNT(*) AS n FROM Misafir" + nerede, parametreler)["n"]
        satirlar = self._tum(
            "SELECT * FROM Misafir" + nerede + " ORDER BY soyad, ad, misafir_id LIMIT %s OFFSET %s",
            parametreler + [limit, offset])
        return toplam, [Misafir.satirdan(s) for s in satirlar]

    def ekle(self, ad, soyad, tc_pasaport_no, telefon, eposta, dogum_tarihi):
        """Giriş hesabı olmayan misafir ekler (resepsiyon, yüz yüze kayıt). misafir_id döndürür."""
        try:
            misafir_id, _ = self._calistir(
                "INSERT INTO Misafir (ad, soyad, tc_pasaport_no, telefon, eposta, dogum_tarihi) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (ad, soyad, tc_pasaport_no, telefon, eposta, dogum_tarihi))
        except mysql.connector.IntegrityError as hata:
            if hata.errno == 1062:
                raise CakismaHatasi(cakisma_mesaji(str(hata)))
            raise
        return misafir_id

"""Odeme tablosuna erişim."""
from models.odeme import Odeme
from repositories.base_repository import BaseRepository


class OdemeRepository(BaseRepository):
    def ekle(self, konaklama_id, tutar, odeme_turu):
        """Ödemeyi kaydeder, oluşan odeme_id'yi döndürür. (IslemLog'a trigger yazar.)"""
        odeme_id, _ = self._calistir(
            "INSERT INTO Odeme (konaklama_id, tutar, odeme_turu) VALUES (%s, %s, %s)",
            (konaklama_id, tutar, odeme_turu))
        return odeme_id

    def bul_id(self, odeme_id):
        satir = self._bir("SELECT * FROM Odeme WHERE odeme_id = %s", (odeme_id,))
        return Odeme.satirdan(satir) if satir else None

    def konaklamanin(self, konaklama_id):
        satirlar = self._tum(
            "SELECT * FROM Odeme WHERE konaklama_id = %s ORDER BY tarih, odeme_id", (konaklama_id,))
        return [Odeme.satirdan(s) for s in satirlar]

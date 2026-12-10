"""EkHizmet tablosuna erişim."""
from models.ek_hizmet import EkHizmet
from repositories.base_repository import BaseRepository


class EkHizmetRepository(BaseRepository):
    _GUNCELLENEBILIR = ("hizmet_adi", "birim_fiyat")
    _AD_MESAJI = "Bu adda bir ek hizmet zaten var."

    def tum(self):
        satirlar = self._tum("SELECT * FROM EkHizmet ORDER BY hizmet_adi")
        return [EkHizmet.satirdan(s) for s in satirlar]

    def bul_id(self, hizmet_id):
        satir = self._bir("SELECT * FROM EkHizmet WHERE hizmet_id = %s", (hizmet_id,))
        return EkHizmet.satirdan(satir) if satir else None

    def ekle(self, hizmet_adi, birim_fiyat):
        hizmet_id, _ = self._benzersiz_calistir(
            "INSERT INTO EkHizmet (hizmet_adi, birim_fiyat) VALUES (%s, %s)",
            (hizmet_adi, birim_fiyat), self._AD_MESAJI)
        return hizmet_id

    def guncelle(self, hizmet_id, alanlar):
        self._guncelle("EkHizmet", "hizmet_id", hizmet_id, alanlar,
                       self._GUNCELLENEBILIR, self._AD_MESAJI)

    def sil(self, hizmet_id):
        self._calistir("DELETE FROM EkHizmet WHERE hizmet_id = %s", (hizmet_id,))

    def kullanim_sayisi(self, hizmet_id):
        """Bu hizmetin kaç konaklama kaleminde kullanıldığı."""
        return self._bir(
            "SELECT COUNT(*) AS n FROM KonaklamaHizmeti WHERE hizmet_id = %s", (hizmet_id,))["n"]

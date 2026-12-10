"""OdaTipi tablosuna erişim."""
from models.oda_tipi import OdaTipi
from repositories.base_repository import BaseRepository

_AD_MESAJI = "Bu adda bir oda tipi zaten var."


class OdaTipiRepository(BaseRepository):
    _GUNCELLENEBILIR = ("tip_adi", "kapasite", "aciklama", "temel_fiyat")

    def tum(self):
        satirlar = self._tum("SELECT * FROM OdaTipi ORDER BY temel_fiyat")
        return [OdaTipi.satirdan(s) for s in satirlar]

    def bul_id(self, tip_id):
        satir = self._bir("SELECT * FROM OdaTipi WHERE tip_id = %s", (tip_id,))
        return OdaTipi.satirdan(satir) if satir else None

    def ekle(self, tip_adi, kapasite, aciklama, temel_fiyat):
        tip_id, _ = self._benzersiz_calistir(
            "INSERT INTO OdaTipi (tip_adi, kapasite, aciklama, temel_fiyat) VALUES (%s, %s, %s, %s)",
            (tip_adi, kapasite, aciklama, temel_fiyat), _AD_MESAJI)
        return tip_id

    def guncelle(self, tip_id, alanlar):
        self._guncelle("OdaTipi", "tip_id", tip_id, alanlar, self._GUNCELLENEBILIR, _AD_MESAJI)

    def sil(self, tip_id):
        self._calistir("DELETE FROM OdaTipi WHERE tip_id = %s", (tip_id,))

    def oda_sayisi(self, tip_id):
        return self._bir("SELECT COUNT(*) AS n FROM Oda WHERE tip_id = %s", (tip_id,))["n"]

    def sezon_sayisi(self, tip_id):
        return self._bir("SELECT COUNT(*) AS n FROM SezonFiyati WHERE tip_id = %s", (tip_id,))["n"]

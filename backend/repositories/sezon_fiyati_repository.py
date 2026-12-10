"""SezonFiyati tablosuna erişim."""
from models.sezon_fiyati import SezonFiyati
from repositories.base_repository import BaseRepository


class SezonFiyatiRepository(BaseRepository):
    _SECIM = (
        "SELECT s.sezon_id, s.tip_id, ot.tip_adi, s.baslangic_tarihi, s.bitis_tarihi, s.gecelik_fiyat "
        "FROM SezonFiyati s JOIN OdaTipi ot ON ot.tip_id = s.tip_id"
    )
    _GUNCELLENEBILIR = ("tip_id", "baslangic_tarihi", "bitis_tarihi", "gecelik_fiyat")

    def tum(self, tip_id=None):
        sql, parametreler = self._SECIM, []
        if tip_id is not None:
            sql += " WHERE s.tip_id = %s"
            parametreler.append(tip_id)
        satirlar = self._tum(sql + " ORDER BY ot.tip_adi, s.baslangic_tarihi", parametreler)
        return [SezonFiyati.satirdan(s) for s in satirlar]

    def bul_id(self, sezon_id):
        satir = self._bir(self._SECIM + " WHERE s.sezon_id = %s", (sezon_id,))
        return SezonFiyati.satirdan(satir) if satir else None

    def cakisan_sayisi(self, tip_id, baslangic, bitis, haric_id=None):
        """Aynı oda tipinde verilen tarih aralığıyla kesişen sezon sayısı."""
        sql = ("SELECT COUNT(*) AS n FROM SezonFiyati WHERE tip_id = %s "
               "AND baslangic_tarihi <= %s AND bitis_tarihi >= %s")
        parametreler = [tip_id, bitis, baslangic]
        if haric_id is not None:
            sql += " AND sezon_id <> %s"
            parametreler.append(haric_id)
        return self._bir(sql, parametreler)["n"]

    def ekle(self, tip_id, baslangic, bitis, gecelik_fiyat):
        sezon_id, _ = self._calistir(
            "INSERT INTO SezonFiyati (tip_id, baslangic_tarihi, bitis_tarihi, gecelik_fiyat) "
            "VALUES (%s, %s, %s, %s)", (tip_id, baslangic, bitis, gecelik_fiyat))
        return sezon_id

    def guncelle(self, sezon_id, alanlar):
        self._guncelle("SezonFiyati", "sezon_id", sezon_id, alanlar, self._GUNCELLENEBILIR, "")

    def sil(self, sezon_id):
        self._calistir("DELETE FROM SezonFiyati WHERE sezon_id = %s", (sezon_id,))

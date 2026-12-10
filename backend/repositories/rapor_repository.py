"""Rapor sorguları. Hesaplamayı veritabanındaki prosedür ve view'lar yapar."""
from models.aylik_rapor import AylikRapor
from models.bugun_hareket import BugunHareket
from models.oda_durum import OdaDurum
from repositories.base_repository import BaseRepository


class RaporRepository(BaseRepository):
    def aylik(self, yil, ay):
        """sp_aylik_rapor: ayın doluluk oranı ve geliri."""
        _, kumeler = self._prosedur("sp_aylik_rapor", (yil, ay))
        return AylikRapor.satirdan(kumeler[0][0])

    def bugun_giris_cikis(self):
        """vw_bugun_giris_cikis: bugün giriş ve çıkış yapacak misafirler."""
        satirlar = self._tum(
            "SELECT * FROM vw_bugun_giris_cikis ORDER BY islem_turu, oda_no")
        return [BugunHareket.satirdan(s) for s in satirlar]

    def oda_durum(self, durum=None):
        """vw_oda_durum: oda bazında güncel durum. İstenirse duruma göre süzülür."""
        sql = "SELECT * FROM vw_oda_durum"
        parametreler = []
        if durum is not None:
            sql += " WHERE durum = %s"
            parametreler.append(durum)
        satirlar = self._tum(sql + " ORDER BY oda_no", parametreler)
        return [OdaDurum.satirdan(s) for s in satirlar]

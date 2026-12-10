"""IslemLog tablosuna erişim (yalnızca okuma; kayıtları trigger'lar yazar)."""
from models.islem_log import IslemLog
from repositories.base_repository import BaseRepository


class IslemLogRepository(BaseRepository):
    def ara(self, tablo=None, islem=None, kayit_id=None, baslangic=None, bitis_haric=None,
            limit=50, offset=0):
        """Süzülmüş kayıtlar, en yeniden eskiye. (toplam_kayit, liste) döndürür.
        baslangic: bu zamandan itibaren, bitis_haric: bu zamandan önce (datetime)."""
        kosullar, parametreler = [], []
        if tablo is not None:
            kosullar.append("tablo_adi = %s")
            parametreler.append(tablo)
        if islem is not None:
            kosullar.append("islem_turu = %s")
            parametreler.append(islem)
        if kayit_id is not None:
            kosullar.append("kayit_id = %s")
            parametreler.append(kayit_id)
        if baslangic is not None:
            kosullar.append("islem_zamani >= %s")
            parametreler.append(baslangic)
        if bitis_haric is not None:
            kosullar.append("islem_zamani < %s")
            parametreler.append(bitis_haric)
        nerede = (" WHERE " + " AND ".join(kosullar)) if kosullar else ""

        toplam = self._bir("SELECT COUNT(*) AS n FROM IslemLog" + nerede, parametreler)["n"]
        satirlar = self._tum(
            "SELECT * FROM IslemLog" + nerede + " ORDER BY log_id DESC LIMIT %s OFFSET %s",
            parametreler + [limit, offset])
        return toplam, [IslemLog.satirdan(s) for s in satirlar]

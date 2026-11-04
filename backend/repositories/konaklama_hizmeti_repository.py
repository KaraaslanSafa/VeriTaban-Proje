"""KonaklamaHizmeti tablosuna erişim."""
from models.konaklama_hizmeti import KonaklamaHizmeti
from repositories.base_repository import BaseRepository


class KonaklamaHizmetiRepository(BaseRepository):
    _SECIM = (
        "SELECT kh.kh_id, kh.konaklama_id, kh.hizmet_id, h.hizmet_adi, kh.adet, kh.birim_fiyat, "
        "kh.adet * kh.birim_fiyat AS tutar, kh.tarih "
        "FROM KonaklamaHizmeti kh "
        "JOIN EkHizmet h ON h.hizmet_id = kh.hizmet_id"
    )

    def ekle(self, konaklama_id, hizmet_id, adet, birim_fiyat):
        """Satırı ekler, oluşan kh_id'yi döndürür. birim_fiyat satış anındaki fiyattır."""
        kh_id, _ = self._calistir(
            "INSERT INTO KonaklamaHizmeti (konaklama_id, hizmet_id, adet, birim_fiyat) "
            "VALUES (%s, %s, %s, %s)",
            (konaklama_id, hizmet_id, adet, birim_fiyat))
        return kh_id

    def bul_id(self, kh_id):
        satir = self._bir(self._SECIM + " WHERE kh.kh_id = %s", (kh_id,))
        return KonaklamaHizmeti.satirdan(satir) if satir else None

    def konaklamanin(self, konaklama_id):
        satirlar = self._tum(
            self._SECIM + " WHERE kh.konaklama_id = %s ORDER BY kh.tarih, kh.kh_id", (konaklama_id,))
        return [KonaklamaHizmeti.satirdan(s) for s in satirlar]

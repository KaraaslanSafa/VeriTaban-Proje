"""Konaklamaya ek hizmet ekleme ve listeleme iş mantığı."""
from repositories.ek_hizmet_repository import EkHizmetRepository
from repositories.konaklama_hizmeti_repository import KonaklamaHizmetiRepository
from repositories.konaklama_repository import KonaklamaRepository
from utils.dogrulama import pozitif_tamsayi, sinirli_tamsayi
from utils.hatalar import BulunamadiHatasi, CakismaHatasi


class KonaklamaHizmetiService:
    def __init__(self, kh_repo=None, konaklama_repo=None, hizmet_repo=None):
        self._kh = kh_repo or KonaklamaHizmetiRepository()
        self._konaklamalar = konaklama_repo or KonaklamaRepository()
        self._hizmetler = hizmet_repo or EkHizmetRepository()

    def _konaklama_getir(self, konaklama_id):
        konaklama = self._konaklamalar.bul_id(konaklama_id)
        if konaklama is None:
            raise BulunamadiHatasi("Konaklama bulunamadı.")
        return konaklama

    def ekle(self, konaklama_id, veri):
        """Açık konaklamaya hizmet ekler. Gövde: {"hizmet_id": 3, "adet": 2}"""
        hizmet_id = pozitif_tamsayi(veri.get("hizmet_id"), "hizmet_id", zorunlu=True)
        adet = sinirli_tamsayi(veri.get("adet"), "adet", 1, 1, 100)

        konaklama = self._konaklama_getir(konaklama_id)
        if konaklama.gercek_cikis is not None:
            raise CakismaHatasi("Check-out yapılmış konaklamaya hizmet eklenemez.")

        hizmet = self._hizmetler.bul_id(hizmet_id)
        if hizmet is None:
            raise BulunamadiHatasi("Ek hizmet bulunamadı.")

        # Fiyat satış anında kopyalanır; hizmetin fiyatı sonradan değişse de eski kayıt bozulmaz.
        kh_id = self._kh.ekle(konaklama_id, hizmet_id, adet, hizmet.birim_fiyat)
        return self._kh.bul_id(kh_id).sozluk()

    def listele(self, konaklama_id):
        self._konaklama_getir(konaklama_id)
        satirlar = self._kh.konaklamanin(konaklama_id)
        return {
            "konaklama_id": konaklama_id,
            "kalem_sayisi": len(satirlar),
            "hizmet_toplami": sum(s.tutar for s in satirlar),
            "hizmetler": [s.sozluk() for s in satirlar],
        }

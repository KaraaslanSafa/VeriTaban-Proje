"""Misafirin kendi konaklamalarını (geçmiş ve mevcut) görmesi için iş mantığı."""
from repositories.konaklama_hizmeti_repository import KonaklamaHizmetiRepository
from repositories.konaklama_repository import KonaklamaRepository
from repositories.odeme_repository import OdemeRepository
from services.konaklama_hizmeti_service import KonaklamaHizmetiService
from services.konaklama_service import KONAKLAMA_DURUMLARI
from utils.dogrulama import sinirli_tamsayi
from utils.hatalar import BulunamadiHatasi, UygulamaHatasi


class MisafirKonaklamaService:
    def __init__(self, konaklama_repo=None, hizmet_repo=None, odeme_repo=None, hizmet_servisi=None):
        self._konaklamalar = konaklama_repo or KonaklamaRepository()
        self._hizmetler = hizmet_repo or KonaklamaHizmetiRepository()
        self._odemeler = odeme_repo or OdemeRepository()
        self._hizmet_servisi = hizmet_servisi or KonaklamaHizmetiService(konaklama_repo=self._konaklamalar)

    def listele(self, kullanici, filtreler):
        """Giriş yapan misafirin konaklamaları, en yeniden eskiye.
        ?durum=acik (şu an kalıyor) | kapali (geçmiş) &limit &offset"""
        durum = filtreler.get("durum")
        if durum is not None and durum not in KONAKLAMA_DURUMLARI:
            raise UygulamaHatasi("'durum' şunlardan biri olmalıdır: " + ", ".join(KONAKLAMA_DURUMLARI) + ".")
        limit = sinirli_tamsayi(filtreler.get("limit"), "limit", 50, 1, 200)
        offset = sinirli_tamsayi(filtreler.get("offset"), "offset", 0, 0, 1_000_000)

        toplam, liste = self._konaklamalar.ara(
            KONAKLAMA_DURUMLARI.get(durum), limit, offset, misafir_id=kullanici["misafir_id"])
        return {"toplam": toplam, "limit": limit, "offset": offset,
                "konaklamalar": [k.sozluk() for k in liste]}

    def detay(self, kullanici, konaklama_id):
        """Konaklama, hesap özeti, hizmetler ve ödemeler. Yalnızca kendi konaklaması görülebilir."""
        konaklama = self._konaklamalar.bul_id(konaklama_id)
        # Başkasının konaklaması için de 'bulunamadı' denir; böylece numaranın var olup olmadığı sızmaz.
        if konaklama is None or konaklama.misafir_id != kullanici["misafir_id"]:
            raise BulunamadiHatasi("Konaklama bulunamadı.")

        hizmetler = self._hizmetler.konaklamanin(konaklama_id)
        odemeler = self._odemeler.konaklamanin(konaklama_id)
        return {
            "konaklama": konaklama.sozluk(),
            # Çıkış yapılmadıysa tutar rezervasyondaki planlanan çıkış gününe göre tahminidir.
            "hesap_kesin": konaklama.gercek_cikis is not None,
            "hesap": self._konaklamalar.hesap_ozeti(konaklama_id).sozluk(),
            "hizmetler": [h.sozluk() for h in hizmetler],
            "odemeler": [o.sozluk() for o in odemeler],
        }

    def hizmet_al(self, kullanici, konaklama_id, veri):
        """Misafir, kendi açık konaklamasına ek hizmet ekler (fiyat satış anında kopyalanır).
        Kuralları (açık konaklama, geçerli hizmet, adet) KonaklamaHizmetiService denetler."""
        konaklama = self._konaklamalar.bul_id(konaklama_id)
        if konaklama is None or konaklama.misafir_id != kullanici["misafir_id"]:
            raise BulunamadiHatasi("Konaklama bulunamadı.")
        return self._hizmet_servisi.ekle(konaklama_id, veri)

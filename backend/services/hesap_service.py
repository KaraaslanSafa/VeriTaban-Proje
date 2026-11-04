"""Konaklama hesabı (özet) ve ödeme iş mantığı."""
from repositories.konaklama_repository import KonaklamaRepository
from repositories.odeme_repository import OdemeRepository
from utils.dogrulama import pozitif_tutar
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi

ODEME_TURLERI = ("nakit", "kart")


class HesapService:
    def __init__(self, konaklama_repo=None, odeme_repo=None):
        self._konaklamalar = konaklama_repo or KonaklamaRepository()
        self._odemeler = odeme_repo or OdemeRepository()

    def _konaklama_getir(self, konaklama_id):
        konaklama = self._konaklamalar.bul_id(konaklama_id)
        if konaklama is None:
            raise BulunamadiHatasi("Konaklama bulunamadı.")
        return konaklama

    def hesap(self, konaklama_id):
        self._konaklama_getir(konaklama_id)
        return self._konaklamalar.hesap_ozeti(konaklama_id).sozluk()

    def odeme_ekle(self, konaklama_id, veri):
        """Açık konaklamaya ara ödeme (avans) kaydeder. Gövde: {"tutar": 500, "odeme_turu": "nakit"}
        Check-out'ta sp_checkout bu ödemeleri toplam tutardan düşer."""
        tutar = pozitif_tutar(veri.get("tutar"), "tutar")
        odeme_turu = veri.get("odeme_turu")
        if odeme_turu not in ODEME_TURLERI:
            raise UygulamaHatasi("'odeme_turu' şunlardan biri olmalıdır: " + ", ".join(ODEME_TURLERI) + ".")

        konaklama = self._konaklama_getir(konaklama_id)
        if konaklama.gercek_cikis is not None:
            raise CakismaHatasi("Check-out yapılmış konaklamaya ödeme eklenemez.")

        kalan = self._konaklamalar.hesap_ozeti(konaklama_id).kalan_tutar
        if tutar > kalan:
            raise UygulamaHatasi(f"Ödeme kalan tutardan fazla olamaz (kalan: {kalan}).")

        odeme_id = self._odemeler.ekle(konaklama_id, tutar, odeme_turu)
        return {
            "odeme": self._odemeler.bul_id(odeme_id).sozluk(),
            "hesap": self._konaklamalar.hesap_ozeti(konaklama_id).sozluk(),
        }

    def odemeleri_listele(self, konaklama_id):
        self._konaklama_getir(konaklama_id)
        odemeler = self._odemeler.konaklamanin(konaklama_id)
        return {
            "konaklama_id": konaklama_id,
            "odeme_sayisi": len(odemeler),
            "odenen_toplam": sum(o.tutar for o in odemeler),
            "odemeler": [o.sozluk() for o in odemeler],
        }

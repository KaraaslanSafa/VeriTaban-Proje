"""Oda tipi iş mantığı."""
from repositories.oda_tipi_repository import OdaTipiRepository
from utils.dogrulama import (bilinmeyen_alan_kontrol, opsiyonel_metin, pozitif_tutar,
                             zorunlu_metin, zorunlu_tamsayi)
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi

ALANLAR = ("tip_adi", "kapasite", "aciklama", "temel_fiyat")


class OdaTipiService:
    def __init__(self, oda_tipi_repo=None):
        self._tipler = oda_tipi_repo or OdaTipiRepository()

    def listele(self):
        tipler = self._tipler.tum()
        return {"oda_tipi_sayisi": len(tipler), "oda_tipleri": [t.sozluk() for t in tipler]}

    def getir(self, tip_id):
        tip = self._tipler.bul_id(tip_id)
        if tip is None:
            raise BulunamadiHatasi("Oda tipi bulunamadı.")
        return tip.sozluk()

    def ekle(self, veri):
        """Gövde: tip_adi, kapasite, temel_fiyat, aciklama (isteğe bağlı)"""
        tip_id = self._tipler.ekle(
            zorunlu_metin(veri.get("tip_adi"), "tip_adi", 30),
            zorunlu_tamsayi(veri.get("kapasite"), "kapasite", 1, 20),
            opsiyonel_metin(veri.get("aciklama"), "aciklama", 255),
            pozitif_tutar(veri.get("temel_fiyat"), "temel_fiyat"))
        return self.getir(tip_id)

    def guncelle(self, tip_id, veri):
        """Gönderilen alanlar güncellenir, gönderilmeyenler değişmez."""
        self.getir(tip_id)  # yoksa 404
        if not veri:
            raise UygulamaHatasi("Güncellenecek en az bir alan gönderin.")
        bilinmeyen_alan_kontrol(veri, ALANLAR)

        alanlar = {}
        if "tip_adi" in veri:
            alanlar["tip_adi"] = zorunlu_metin(veri["tip_adi"], "tip_adi", 30)
        if "kapasite" in veri:
            alanlar["kapasite"] = zorunlu_tamsayi(veri["kapasite"], "kapasite", 1, 20)
        if "aciklama" in veri:
            alanlar["aciklama"] = opsiyonel_metin(veri["aciklama"], "aciklama", 255)
        if "temel_fiyat" in veri:
            alanlar["temel_fiyat"] = pozitif_tutar(veri["temel_fiyat"], "temel_fiyat")

        self._tipler.guncelle(tip_id, alanlar)
        return self.getir(tip_id)

    def sil(self, tip_id):
        self.getir(tip_id)
        if self._tipler.oda_sayisi(tip_id) > 0:
            raise CakismaHatasi("Bu tipte odalar var, silinemez. Önce odaları başka tipe taşıyın.")
        if self._tipler.sezon_sayisi(tip_id) > 0:
            raise CakismaHatasi("Bu oda tipinin sezon fiyatları var, önce onları silin.")
        self._tipler.sil(tip_id)
        return {"mesaj": "Oda tipi silindi.", "tip_id": tip_id}

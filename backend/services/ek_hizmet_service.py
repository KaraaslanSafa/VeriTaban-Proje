"""Ek hizmet kataloğu iş mantığı."""
from repositories.ek_hizmet_repository import EkHizmetRepository
from utils.dogrulama import bilinmeyen_alan_kontrol, pozitif_tutar, zorunlu_metin
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi


class EkHizmetService:
    def __init__(self, ek_hizmet_repo=None):
        self._hizmetler = ek_hizmet_repo or EkHizmetRepository()

    def listele(self):
        hizmetler = self._hizmetler.tum()
        return {"hizmet_sayisi": len(hizmetler), "hizmetler": [h.sozluk() for h in hizmetler]}

    def getir(self, hizmet_id):
        hizmet = self._hizmetler.bul_id(hizmet_id)
        if hizmet is None:
            raise BulunamadiHatasi("Ek hizmet bulunamadı.")
        return hizmet.sozluk()

    def ekle(self, veri):
        """Gövde: hizmet_adi, birim_fiyat"""
        hizmet_id = self._hizmetler.ekle(
            zorunlu_metin(veri.get("hizmet_adi"), "hizmet_adi", 60),
            pozitif_tutar(veri.get("birim_fiyat"), "birim_fiyat"))
        return self.getir(hizmet_id)

    def guncelle(self, hizmet_id, veri):
        """Fiyat değişikliği yalnızca sonradan eklenecek kalemleri etkiler;
        geçmiş kalemlerde satış anındaki fiyat saklanır."""
        self.getir(hizmet_id)
        if not veri:
            raise UygulamaHatasi("Güncellenecek en az bir alan gönderin.")
        bilinmeyen_alan_kontrol(veri, ("hizmet_adi", "birim_fiyat"))

        alanlar = {}
        if "hizmet_adi" in veri:
            alanlar["hizmet_adi"] = zorunlu_metin(veri["hizmet_adi"], "hizmet_adi", 60)
        if "birim_fiyat" in veri:
            alanlar["birim_fiyat"] = pozitif_tutar(veri["birim_fiyat"], "birim_fiyat")
        self._hizmetler.guncelle(hizmet_id, alanlar)
        return self.getir(hizmet_id)

    def sil(self, hizmet_id):
        self.getir(hizmet_id)
        if self._hizmetler.kullanim_sayisi(hizmet_id) > 0:
            raise CakismaHatasi(
                "Bu hizmet konaklama hesaplarında kullanılmış, silinemez. Fiyatını güncelleyebilirsiniz.")
        self._hizmetler.sil(hizmet_id)
        return {"mesaj": "Ek hizmet silindi.", "hizmet_id": hizmet_id}

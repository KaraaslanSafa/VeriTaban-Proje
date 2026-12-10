"""Misafir yönetimi iş mantığı (resepsiyon için arama ve ekleme)."""
from repositories.misafir_repository import MisafirRepository
from utils.dogrulama import (dogum_tarihi_coz, eposta_coz, kimlik_no_coz, opsiyonel_telefon,
                             sinirli_tamsayi, zorunlu_metin)
from utils.hatalar import BulunamadiHatasi, UygulamaHatasi


class MisafirService:
    def __init__(self, misafir_repo=None):
        self._misafirler = misafir_repo or MisafirRepository()

    def listele(self, filtreler):
        """?ara=yılmaz (ad-soyad, e-posta, TC/pasaport, telefon) &limit=50 &offset=0"""
        aranan = (filtreler.get("ara") or "").strip()
        if len(aranan) > 100:
            raise UygulamaHatasi("'ara' en fazla 100 karakter olabilir.")
        limit = sinirli_tamsayi(filtreler.get("limit"), "limit", 50, 1, 200)
        offset = sinirli_tamsayi(filtreler.get("offset"), "offset", 0, 0, 1_000_000)

        toplam, liste = self._misafirler.ara(aranan or None, limit, offset)
        return {"toplam": toplam, "limit": limit, "offset": offset,
                "misafirler": [m.sozluk() for m in liste]}

    def getir(self, misafir_id):
        misafir = self._misafirler.bul_id(misafir_id)
        if misafir is None:
            raise BulunamadiHatasi("Misafir bulunamadı.")
        return misafir.sozluk()

    def ekle(self, veri):
        """Resepsiyonun yüz yüze eklediği misafir (giriş hesabı açılmaz).
        Gövde: ad, soyad, tc_pasaport_no, eposta, telefon (ops.), dogum_tarihi (ops.)"""
        misafir_id = self._misafirler.ekle(
            zorunlu_metin(veri.get("ad"), "ad", 50),
            zorunlu_metin(veri.get("soyad"), "soyad", 50),
            kimlik_no_coz(veri.get("tc_pasaport_no")),
            opsiyonel_telefon(veri.get("telefon")),
            eposta_coz(veri.get("eposta")),
            dogum_tarihi_coz(veri.get("dogum_tarihi")))
        return self.getir(misafir_id)

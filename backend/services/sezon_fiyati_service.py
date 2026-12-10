"""Sezon fiyatı iş mantığı.

Not: Konaklama tutarları veritabanı fonksiyonlarıyla o an hesaplanır. Bir sezonu
değiştirmek ya da silmek, henüz kapatılmamış konaklamaların tutarını etkiler.
"""
from repositories.oda_tipi_repository import OdaTipiRepository
from repositories.sezon_fiyati_repository import SezonFiyatiRepository
from utils.dogrulama import bilinmeyen_alan_kontrol, pozitif_tamsayi, pozitif_tutar, tarih_coz
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi

ALANLAR = ("tip_id", "baslangic_tarihi", "bitis_tarihi", "gecelik_fiyat")


class SezonFiyatiService:
    def __init__(self, sezon_repo=None, oda_tipi_repo=None):
        self._sezonlar = sezon_repo or SezonFiyatiRepository()
        self._tipler = oda_tipi_repo or OdaTipiRepository()

    def listele(self, filtreler):
        """?tip_id=2 (isteğe bağlı)"""
        tip_id = pozitif_tamsayi(filtreler.get("tip_id"), "tip_id")
        sezonlar = self._sezonlar.tum(tip_id)
        return {"sezon_sayisi": len(sezonlar), "sezonlar": [s.sozluk() for s in sezonlar]}

    def getir(self, sezon_id):
        sezon = self._sezonlar.bul_id(sezon_id)
        if sezon is None:
            raise BulunamadiHatasi("Sezon fiyatı bulunamadı.")
        return sezon

    def _dogrula(self, tip_id, baslangic, bitis, haric_id=None):
        if self._tipler.bul_id(tip_id) is None:
            raise BulunamadiHatasi("Oda tipi bulunamadı.")
        if bitis < baslangic:
            raise UygulamaHatasi("Bitiş tarihi başlangıç tarihinden önce olamaz.")
        # Çakışan sezonlar aynı geceye iki fiyat verirdi; bu yüzden engellenir.
        if self._sezonlar.cakisan_sayisi(tip_id, baslangic, bitis, haric_id) > 0:
            raise CakismaHatasi(
                "Bu oda tipi için seçilen tarihlerle çakışan başka bir sezon fiyatı var.")

    def ekle(self, veri):
        """Gövde: tip_id, baslangic_tarihi, bitis_tarihi (bu gün dahil), gecelik_fiyat"""
        tip_id = pozitif_tamsayi(veri.get("tip_id"), "tip_id", zorunlu=True)
        baslangic = tarih_coz(veri.get("baslangic_tarihi"), "baslangic_tarihi")
        bitis = tarih_coz(veri.get("bitis_tarihi"), "bitis_tarihi")
        fiyat = pozitif_tutar(veri.get("gecelik_fiyat"), "gecelik_fiyat")
        self._dogrula(tip_id, baslangic, bitis)
        return self.getir(self._sezonlar.ekle(tip_id, baslangic, bitis, fiyat)).sozluk()

    def guncelle(self, sezon_id, veri):
        mevcut = self.getir(sezon_id)
        if not veri:
            raise UygulamaHatasi("Güncellenecek en az bir alan gönderin.")
        bilinmeyen_alan_kontrol(veri, ALANLAR)

        tip_id = (pozitif_tamsayi(veri["tip_id"], "tip_id", zorunlu=True)
                  if "tip_id" in veri else mevcut.tip_id)
        baslangic = (tarih_coz(veri["baslangic_tarihi"], "baslangic_tarihi")
                     if "baslangic_tarihi" in veri else mevcut.baslangic_tarihi)
        bitis = (tarih_coz(veri["bitis_tarihi"], "bitis_tarihi")
                 if "bitis_tarihi" in veri else mevcut.bitis_tarihi)
        alanlar = {"tip_id": tip_id, "baslangic_tarihi": baslangic, "bitis_tarihi": bitis}
        if "gecelik_fiyat" in veri:
            alanlar["gecelik_fiyat"] = pozitif_tutar(veri["gecelik_fiyat"], "gecelik_fiyat")

        self._dogrula(tip_id, baslangic, bitis, haric_id=sezon_id)
        self._sezonlar.guncelle(sezon_id, alanlar)
        return self.getir(sezon_id).sozluk()

    def sil(self, sezon_id):
        self.getir(sezon_id)
        self._sezonlar.sil(sezon_id)
        return {"mesaj": "Sezon fiyatı silindi.", "sezon_id": sezon_id}

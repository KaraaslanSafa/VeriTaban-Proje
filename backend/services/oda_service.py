"""Oda iş mantığı."""
from datetime import date

from repositories.oda_repository import OdaRepository
from repositories.oda_tipi_repository import OdaTipiRepository
from utils.dogrulama import (bilinmeyen_alan_kontrol, pozitif_tamsayi, tarih_coz,
                             zorunlu_metin, zorunlu_tamsayi)
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi

GECERLI_DURUMLAR = ("bos", "dolu", "temizlikte", "bakimda")


class OdaService:
    def __init__(self, oda_repo=None, oda_tipi_repo=None):
        self._odalar = oda_repo or OdaRepository()
        self._tipler = oda_tipi_repo or OdaTipiRepository()

    def bos_odalari_ara(self, giris, cikis, tip_id=None, kisi=None):
        giris_tarihi = tarih_coz(giris, "giris")
        cikis_tarihi = tarih_coz(cikis, "cikis")
        tip_id = pozitif_tamsayi(tip_id, "tip_id")
        kisi = pozitif_tamsayi(kisi, "kisi")

        if giris_tarihi < date.today():
            raise UygulamaHatasi("Giriş tarihi geçmişte olamaz.")
        if cikis_tarihi <= giris_tarihi:
            raise UygulamaHatasi("Çıkış tarihi giriş tarihinden sonra olmalıdır.")

        odalar = self._odalar.bos_odalar(giris_tarihi, cikis_tarihi, tip_id, kisi)
        return {
            "giris": giris_tarihi.isoformat(),
            "cikis": cikis_tarihi.isoformat(),
            "gece_sayisi": (cikis_tarihi - giris_tarihi).days,
            "oda_sayisi": len(odalar),
            "odalar": [oda.sozluk() for oda in odalar],
        }

    def listele(self, tip_id=None, durum=None):
        tip_id = pozitif_tamsayi(tip_id, "tip_id")
        if durum is not None and durum not in GECERLI_DURUMLAR:
            raise UygulamaHatasi(
                "'durum' şunlardan biri olmalıdır: " + ", ".join(GECERLI_DURUMLAR) + ".")
        odalar = self._odalar.tum(tip_id, durum)
        return {"oda_sayisi": len(odalar), "odalar": [oda.sozluk() for oda in odalar]}

    def getir(self, oda_id):
        oda = self._odalar.bul_id(oda_id)
        if oda is None:
            raise BulunamadiHatasi("Oda bulunamadı.")
        return oda.sozluk()

    # ---- yönetici işlemleri: ekleme, güncelleme, silme ----

    def _tip_var_mi(self, tip_id):
        if self._tipler.bul_id(tip_id) is None:
            raise BulunamadiHatasi("Oda tipi bulunamadı.")

    @staticmethod
    def _durum_coz(deger):
        if deger not in GECERLI_DURUMLAR:
            raise UygulamaHatasi("'durum' şunlardan biri olmalıdır: " + ", ".join(GECERLI_DURUMLAR) + ".")
        return deger

    def ekle(self, veri):
        """Gövde: oda_no, kat, tip_id, durum (isteğe bağlı, varsayılan 'bos')"""
        oda_no = zorunlu_metin(veri.get("oda_no"), "oda_no", 10)
        kat = zorunlu_tamsayi(veri.get("kat"), "kat", -3, 100)
        tip_id = pozitif_tamsayi(veri.get("tip_id"), "tip_id", zorunlu=True)
        durum = self._durum_coz(veri.get("durum", "bos"))
        if durum == "dolu":
            raise UygulamaHatasi("'dolu' durumu yalnızca check-in ile verilir.")
        self._tip_var_mi(tip_id)

        return self.getir(self._odalar.ekle(oda_no, kat, tip_id, durum))

    def guncelle(self, oda_id, veri):
        """Gönderilen alanlar güncellenir: oda_no, kat, tip_id, durum."""
        oda = self._odalar.bul_id(oda_id)
        if oda is None:
            raise BulunamadiHatasi("Oda bulunamadı.")
        if not veri:
            raise UygulamaHatasi("Güncellenecek en az bir alan gönderin.")
        bilinmeyen_alan_kontrol(veri, ("oda_no", "kat", "tip_id", "durum"))

        alanlar = {}
        if "oda_no" in veri:
            alanlar["oda_no"] = zorunlu_metin(veri["oda_no"], "oda_no", 10)
        if "kat" in veri:
            alanlar["kat"] = zorunlu_tamsayi(veri["kat"], "kat", -3, 100)
        if "tip_id" in veri:
            tip_id = pozitif_tamsayi(veri["tip_id"], "tip_id", zorunlu=True)
            self._tip_var_mi(tip_id)
            alanlar["tip_id"] = tip_id
        if "durum" in veri:
            yeni = self._durum_coz(veri["durum"])
            # 'dolu' durumunu check-in/check-out trigger'ları yönetir, elle değiştirilmez.
            if yeni == "dolu" and oda.durum != "dolu":
                raise UygulamaHatasi("'dolu' durumu yalnızca check-in ile verilir.")
            if oda.durum == "dolu" and yeni != "dolu":
                raise CakismaHatasi("Odada konaklayan misafir var, durumu değiştirilemez (önce check-out).")
            alanlar["durum"] = yeni

        self._odalar.guncelle(oda_id, alanlar)
        return self.getir(oda_id)

    def sil(self, oda_id):
        oda = self._odalar.bul_id(oda_id)
        if oda is None:
            raise BulunamadiHatasi("Oda bulunamadı.")
        if oda.durum == "dolu":
            raise CakismaHatasi("Odada konaklayan misafir var, silinemez.")
        if self._odalar.rezervasyon_sayisi(oda_id) > 0:
            raise CakismaHatasi(
                "Rezervasyon geçmişi olan oda silinemez. Kullanımdan kaldırmak için durumunu 'bakimda' yapın.")
        self._odalar.sil(oda_id)
        return {"mesaj": "Oda silindi.", "oda_id": oda_id}

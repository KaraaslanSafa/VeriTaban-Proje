"""Rapor iş mantığı."""
from collections import Counter
from datetime import date

from repositories.rapor_repository import RaporRepository
from utils.dogrulama import sinirli_tamsayi
from utils.hatalar import UygulamaHatasi

ODA_DURUMLARI = ("bos", "dolu", "temizlikte", "bakimda")


class RaporService:
    def __init__(self, rapor_repo=None):
        self._raporlar = rapor_repo or RaporRepository()

    def aylik(self, filtreler):
        """?yil=2026&ay=11  (verilmezse içinde bulunulan yıl ve ay)"""
        bugun = date.today()
        yil = sinirli_tamsayi(filtreler.get("yil"), "yil", bugun.year, 2000, 2100)
        ay = sinirli_tamsayi(filtreler.get("ay"), "ay", bugun.month, 1, 12)
        return self._raporlar.aylik(yil, ay).sozluk()

    def bugun_giris_cikis(self):
        """Bugün giriş yapacak (check-in bekleyen) ve çıkış yapacak (içeride kalan) misafirler."""
        hareketler = self._raporlar.bugun_giris_cikis()
        sayim = Counter(h.islem_turu for h in hareketler)
        return {
            "tarih": date.today().isoformat(),
            "giris_sayisi": sayim["GIRIS"],
            "cikis_sayisi": sayim["CIKIS"],
            "hareketler": [h.sozluk() for h in hareketler],
        }

    def oda_durum(self, filtreler):
        """?durum=bos|dolu|temizlikte|bakimda (verilmezse tüm odalar)"""
        durum = filtreler.get("durum")
        if durum is not None and durum not in ODA_DURUMLARI:
            raise UygulamaHatasi("'durum' şunlardan biri olmalıdır: " + ", ".join(ODA_DURUMLARI) + ".")
        odalar = self._raporlar.oda_durum(durum)
        sayim = Counter(o.durum for o in odalar)
        return {
            "oda_sayisi": len(odalar),
            "durum_ozeti": {d: sayim[d] for d in ODA_DURUMLARI},
            "odalar": [o.sozluk() for o in odalar],
        }

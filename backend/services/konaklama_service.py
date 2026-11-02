"""Konaklama (check-in) iş mantığı."""
from datetime import date

from repositories.konaklama_repository import KonaklamaRepository
from repositories.oda_repository import OdaRepository
from repositories.rezervasyon_repository import RezervasyonRepository
from utils.dogrulama import pozitif_tamsayi, sinirli_tamsayi
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi

KONAKLAMA_DURUMLARI = {"acik": True, "kapali": False}


class KonaklamaService:
    def __init__(self, konaklama_repo=None, rezervasyon_repo=None, oda_repo=None):
        self._konaklamalar = konaklama_repo or KonaklamaRepository()
        self._rezervasyonlar = rezervasyon_repo or RezervasyonRepository()
        self._odalar = oda_repo or OdaRepository()

    def check_in(self, kullanici, veri):
        """Onaylı rezervasyon için check-in yapar. kullanici: işlemi yapan personel."""
        rezervasyon_id = pozitif_tamsayi(veri.get("rezervasyon_id"), "rezervasyon_id", zorunlu=True)

        rezervasyon = self._rezervasyonlar.bul_id(rezervasyon_id)
        if rezervasyon is None:
            raise BulunamadiHatasi("Rezervasyon bulunamadı.")
        if rezervasyon.durum != "onayli":
            raise UygulamaHatasi(
                "Yalnızca onaylı rezervasyonla check-in yapılabilir. Şu anki durum: " + rezervasyon.durum + ".")
        if self._rezervasyonlar.konaklama_var_mi(rezervasyon_id):
            raise CakismaHatasi("Bu rezervasyon için zaten check-in yapılmış.")

        bugun = date.today()
        if rezervasyon.giris_tarihi > bugun:
            raise UygulamaHatasi(
                "Check-in giriş tarihinden önce yapılamaz (giriş tarihi: "
                + rezervasyon.giris_tarihi.isoformat() + ").")
        if rezervasyon.cikis_tarihi <= bugun:
            raise UygulamaHatasi("Rezervasyonun çıkış tarihi geçmiş, check-in yapılamaz.")

        oda = self._odalar.bul_id(rezervasyon.oda_id)
        if oda.durum != "bos":
            raise CakismaHatasi(f"Oda şu an müsait değil (durum: {oda.durum}).")

        # Asıl işlemi veritabanındaki sp_checkin yapar (transaction + oda durumu trigger'ı).
        konaklama_id = self._konaklamalar.check_in(rezervasyon_id, kullanici["personel_id"])
        return self._konaklamalar.bul_id(konaklama_id).sozluk()

    def getir(self, konaklama_id):
        konaklama = self._konaklamalar.bul_id(konaklama_id)
        if konaklama is None:
            raise BulunamadiHatasi("Konaklama bulunamadı.")
        return konaklama.sozluk()

    def listele(self, filtreler):
        """?durum=acik (içerideki misafirler) | kapali | boş (hepsi), limit, offset"""
        durum = filtreler.get("durum")
        if durum is not None and durum not in KONAKLAMA_DURUMLARI:
            raise UygulamaHatasi("'durum' şunlardan biri olmalıdır: " + ", ".join(KONAKLAMA_DURUMLARI) + ".")
        limit = sinirli_tamsayi(filtreler.get("limit"), "limit", 50, 1, 200)
        offset = sinirli_tamsayi(filtreler.get("offset"), "offset", 0, 0, 1_000_000)

        toplam, liste = self._konaklamalar.ara(KONAKLAMA_DURUMLARI.get(durum), limit, offset)
        return {"toplam": toplam, "limit": limit, "offset": offset,
                "konaklamalar": [k.sozluk() for k in liste]}

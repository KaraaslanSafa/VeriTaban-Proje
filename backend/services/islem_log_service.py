"""İşlem günlüğü (denetim kaydı) iş mantığı."""
from datetime import datetime, time, timedelta

from repositories.islem_log_repository import IslemLogRepository
from utils.dogrulama import opsiyonel_tarih, pozitif_tamsayi, sinirli_tamsayi
from utils.hatalar import UygulamaHatasi

TABLOLAR = {"rezervasyon": "Rezervasyon", "odeme": "Odeme"}
ISLEMLER = ("INSERT", "UPDATE", "DELETE")


class IslemLogService:
    def __init__(self, log_repo=None):
        self._kayitlar = log_repo or IslemLogRepository()

    def listele(self, filtreler):
        """?tablo=rezervasyon|odeme &islem=INSERT|UPDATE|DELETE &kayit_id=12
        &baslangic=2026-12-01 &bitis=2026-12-31 &limit=50 &offset=0"""
        tablo = None
        if filtreler.get("tablo"):
            tablo = TABLOLAR.get(filtreler["tablo"].strip().lower())
            if tablo is None:
                raise UygulamaHatasi("'tablo' şunlardan biri olmalıdır: " + ", ".join(TABLOLAR) + ".")

        islem = None
        if filtreler.get("islem"):
            islem = filtreler["islem"].strip().upper()
            if islem not in ISLEMLER:
                raise UygulamaHatasi("'islem' şunlardan biri olmalıdır: " + ", ".join(ISLEMLER) + ".")

        kayit_id = pozitif_tamsayi(filtreler.get("kayit_id"), "kayit_id")
        baslangic_gunu = opsiyonel_tarih(filtreler.get("baslangic"), "baslangic")
        bitis_gunu = opsiyonel_tarih(filtreler.get("bitis"), "bitis")
        if baslangic_gunu and bitis_gunu and bitis_gunu < baslangic_gunu:
            raise UygulamaHatasi("'bitis' tarihi 'baslangic' tarihinden önce olamaz.")

        baslangic = datetime.combine(baslangic_gunu, time.min) if baslangic_gunu else None
        # bitis günü dahil olsun diye ertesi günün başlangıcına kadar (hariç) bakılır
        bitis_haric = datetime.combine(bitis_gunu + timedelta(days=1), time.min) if bitis_gunu else None

        limit = sinirli_tamsayi(filtreler.get("limit"), "limit", 50, 1, 200)
        offset = sinirli_tamsayi(filtreler.get("offset"), "offset", 0, 0, 1_000_000)

        toplam, liste = self._kayitlar.ara(tablo, islem, kayit_id, baslangic, bitis_haric, limit, offset)
        return {"toplam": toplam, "limit": limit, "offset": offset,
                "kayitlar": [k.sozluk() for k in liste]}

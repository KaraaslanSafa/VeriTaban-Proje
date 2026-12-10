"""Rapor iş mantığı."""
from datetime import date

from repositories.rapor_repository import RaporRepository
from utils.dogrulama import sinirli_tamsayi


class RaporService:
    def __init__(self, rapor_repo=None):
        self._raporlar = rapor_repo or RaporRepository()

    def aylik(self, filtreler):
        """?yil=2026&ay=11  (verilmezse içinde bulunulan yıl ve ay)"""
        bugun = date.today()
        yil = sinirli_tamsayi(filtreler.get("yil"), "yil", bugun.year, 2000, 2100)
        ay = sinirli_tamsayi(filtreler.get("ay"), "ay", bugun.month, 1, 12)
        return self._raporlar.aylik(yil, ay).sozluk()

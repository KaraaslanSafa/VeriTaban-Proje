"""Ek hizmet kataloğu iş mantığı."""
from repositories.ek_hizmet_repository import EkHizmetRepository


class EkHizmetService:
    def __init__(self, ek_hizmet_repo=None):
        self._hizmetler = ek_hizmet_repo or EkHizmetRepository()

    def listele(self):
        hizmetler = self._hizmetler.tum()
        return {"hizmet_sayisi": len(hizmetler), "hizmetler": [h.sozluk() for h in hizmetler]}

"""Rapor sorguları. Hesaplamayı veritabanındaki prosedür ve view'lar yapar."""
from models.aylik_rapor import AylikRapor
from repositories.base_repository import BaseRepository


class RaporRepository(BaseRepository):
    def aylik(self, yil, ay):
        """sp_aylik_rapor: ayın doluluk oranı ve geliri."""
        _, kumeler = self._prosedur("sp_aylik_rapor", (yil, ay))
        return AylikRapor.satirdan(kumeler[0][0])

"""EkHizmet tablosuna erişim."""
from models.ek_hizmet import EkHizmet
from repositories.base_repository import BaseRepository


class EkHizmetRepository(BaseRepository):
    def tum(self):
        satirlar = self._tum("SELECT * FROM EkHizmet ORDER BY hizmet_adi")
        return [EkHizmet.satirdan(s) for s in satirlar]

    def bul_id(self, hizmet_id):
        satir = self._bir("SELECT * FROM EkHizmet WHERE hizmet_id = %s", (hizmet_id,))
        return EkHizmet.satirdan(satir) if satir else None

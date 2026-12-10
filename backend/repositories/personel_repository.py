"""Personel tablosuna erişim."""
from models.personel import Personel
from repositories.base_repository import BaseRepository


class PersonelRepository(BaseRepository):
    def bul_id(self, personel_id):
        satir = self._bir("SELECT * FROM Personel WHERE personel_id = %s", (personel_id,))
        return Personel.satirdan(satir) if satir else None

    def kat_gorevlileri(self):
        satirlar = self._tum(
            "SELECT * FROM Personel WHERE gorev = 'kat_gorevlisi' ORDER BY ad, soyad")
        return [Personel.satirdan(s) for s in satirlar]

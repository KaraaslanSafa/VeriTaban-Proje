"""Kullanici tablosuna erişim."""
from models.kullanici import Kullanici
from repositories.base_repository import BaseRepository


class KullaniciRepository(BaseRepository):
    def bul_kullanici_adi(self, kullanici_adi):
        satir = self._bir("SELECT * FROM Kullanici WHERE kullanici_adi = %s", (kullanici_adi,))
        return Kullanici.satirdan(satir) if satir else None

    def bul_id(self, kullanici_id):
        satir = self._bir("SELECT * FROM Kullanici WHERE kullanici_id = %s", (kullanici_id,))
        return Kullanici.satirdan(satir) if satir else None

    def bul_telefon(self, rakamlar):
        """Misafirin telefonuyla eşleşen kullanıcılar. Kayıtlı telefondaki boşluk/tire/artı yok sayılır,
        son 10 hane karşılaştırılır (0555..., +90 555... ve 555... aynı numaradır).
        Telefon benzersiz olmadığı için birden fazla kullanıcı dönebilir."""
        satirlar = self._tum(
            "SELECT k.* FROM Kullanici k JOIN Misafir m ON m.misafir_id = k.misafir_id "
            "WHERE k.rol = 'misafir' AND m.telefon IS NOT NULL "
            "AND RIGHT(REGEXP_REPLACE(m.telefon, '[^0-9]', ''), 10) = %s", (rakamlar[-10:],))
        return [Kullanici.satirdan(s) for s in satirlar]

"""Personel tablosuna erişim. Giriş hesabı (Kullanici) işlemleri aynı transaction içinde yapılır."""
from models.personel import Personel
from repositories.base_repository import BaseRepository

_EPOSTA_MESAJI = "Bu e-posta adresi zaten kayıtlı."


class PersonelRepository(BaseRepository):
    _SECIM = (
        "SELECT p.personel_id, p.ad, p.soyad, p.gorev, p.ise_giris_tarihi, k.kullanici_adi "
        "FROM Personel p LEFT JOIN Kullanici k ON k.personel_id = p.personel_id"
    )

    def bul_id(self, personel_id):
        satir = self._bir(self._SECIM + " WHERE p.personel_id = %s", (personel_id,))
        return Personel.satirdan(satir) if satir else None

    def kat_gorevlileri(self):
        satirlar = self._tum(
            self._SECIM + " WHERE p.gorev = 'kat_gorevlisi' ORDER BY p.ad, p.soyad")
        return [Personel.satirdan(s) for s in satirlar]

    def ara(self, gorev=None, limit=50, offset=0):
        """(toplam_kayit, liste) döndürür."""
        nerede, parametreler = "", []
        if gorev is not None:
            nerede = " WHERE p.gorev = %s"
            parametreler.append(gorev)
        toplam = self._bir("SELECT COUNT(*) AS n FROM Personel p" + nerede, parametreler)["n"]
        satirlar = self._tum(
            self._SECIM + nerede + " ORDER BY p.soyad, p.ad, p.personel_id LIMIT %s OFFSET %s",
            parametreler + [limit, offset])
        return toplam, [Personel.satirdan(s) for s in satirlar]

    def ekle(self, ad, soyad, gorev, ise_giris_tarihi, kullanici_adi=None, sifre_hash=None):
        """Personeli ekler; kullanici_adi verildiyse giriş hesabını (rol = görev) aynı transaction'da açar."""
        def is_(imlec):
            imlec.execute(
                "INSERT INTO Personel (ad, soyad, gorev, ise_giris_tarihi) VALUES (%s, %s, %s, %s)",
                (ad, soyad, gorev, ise_giris_tarihi))
            personel_id = imlec.lastrowid
            if kullanici_adi is not None:
                imlec.execute(
                    "INSERT INTO Kullanici (kullanici_adi, sifre_hash, rol, personel_id) "
                    "VALUES (%s, %s, %s, %s)", (kullanici_adi, sifre_hash, gorev, personel_id))
            return personel_id
        return self._islem(is_, _EPOSTA_MESAJI)

    def hesap_ekle(self, personel_id, kullanici_adi, sifre_hash, rol):
        self._benzersiz_calistir(
            "INSERT INTO Kullanici (kullanici_adi, sifre_hash, rol, personel_id) VALUES (%s, %s, %s, %s)",
            (kullanici_adi, sifre_hash, rol, personel_id), _EPOSTA_MESAJI)

    def guncelle(self, personel_id, alanlar, yeni_rol=None):
        """Personel alanlarını günceller. yeni_rol verilirse giriş hesabının rolü de aynı transaction'da değişir."""
        izinli = ("ad", "soyad", "gorev", "ise_giris_tarihi")
        sutunlar = [s for s in alanlar if s in izinli]

        def is_(imlec):
            if sutunlar:
                imlec.execute(
                    "UPDATE Personel SET " + ", ".join(s + " = %s" for s in sutunlar)
                    + " WHERE personel_id = %s",
                    [alanlar[s] for s in sutunlar] + [personel_id])
            if yeni_rol is not None:
                imlec.execute("UPDATE Kullanici SET rol = %s WHERE personel_id = %s",
                              (yeni_rol, personel_id))
        self._islem(is_)

    def sil(self, personel_id):
        """Giriş hesabını (varsa) ve personeli aynı transaction'da siler."""
        def is_(imlec):
            imlec.execute("DELETE FROM Kullanici WHERE personel_id = %s", (personel_id,))
            imlec.execute("DELETE FROM Personel WHERE personel_id = %s", (personel_id,))
        self._islem(is_)

    def islem_gecmisi_sayisi(self, personel_id):
        """Personelin check-in/check-out yaptığı konaklama ve temizlik kayıtlarının toplamı."""
        konaklama = self._bir(
            "SELECT COUNT(*) AS n FROM Konaklama WHERE personel_id = %s OR cikis_personel_id = %s",
            (personel_id, personel_id))["n"]
        temizlik = self._bir(
            "SELECT COUNT(*) AS n FROM TemizlikKaydi WHERE personel_id = %s", (personel_id,))["n"]
        return konaklama + temizlik

    def diger_yonetici_sayisi(self, personel_id):
        """Bu personel dışındaki yönetici hesaplarının sayısı."""
        return self._bir(
            "SELECT COUNT(*) AS n FROM Kullanici WHERE rol = 'yonetici' AND personel_id <> %s",
            (personel_id,))["n"]

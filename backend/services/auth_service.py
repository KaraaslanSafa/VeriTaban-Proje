"""Giriş (kimlik doğrulama) iş mantığı."""
import re

from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash

from repositories.kullanici_repository import KullaniciRepository
from utils.hatalar import BulunamadiHatasi, UygulamaHatasi, YetkisizHatasi


class AuthService:
    def __init__(self, kullanici_repo=None):
        self._kullanicilar = kullanici_repo or KullaniciRepository()

    def giris(self, kullanici_adi, parola):
        if not kullanici_adi or not parola:
            raise UygulamaHatasi("Kullanıcı adı ve parola zorunludur.")

        kullanici = self._kullaniciyi_bul(kullanici_adi.strip(), parola)
        # Kullanıcı yok ya da parola yanlışsa aynı mesaj verilir,
        # böylece hangi e-posta veya telefonların kayıtlı olduğu dışarıdan anlaşılamaz.
        if kullanici is None:
            raise YetkisizHatasi("Kullanıcı adı veya parola hatalı.")

        token = create_access_token(
            identity=str(kullanici.kullanici_id),
            additional_claims={
                "rol": kullanici.rol,
                "misafir_id": kullanici.misafir_id,
                "personel_id": kullanici.personel_id,
            },
        )
        return {"access_token": token, "kullanici": kullanici.genel_bilgi()}

    def _kullaniciyi_bul(self, girilen, parola):
        """E-posta (@ içerir) ya da telefon ile arar; parolası doğru olan kullanıcıyı döndürür."""
        if "@" in girilen:
            adaylar = [self._kullanicilar.bul_kullanici_adi(girilen)]
            if girilen != girilen.lower():
                adaylar.append(self._kullanicilar.bul_kullanici_adi(girilen.lower()))
        else:
            rakamlar = re.sub(r"\D", "", girilen)
            if len(rakamlar) < 7:
                return None
            # Telefon benzersiz olmadığından aynı numaralı birkaç misafir olabilir; parolası uyan seçilir.
            adaylar = self._kullanicilar.bul_telefon(rakamlar)
        for aday in adaylar:
            if aday is not None and check_password_hash(aday.sifre_hash, parola):
                return aday
        return None

    def kimlik(self, kullanici_id):
        kullanici = self._kullanicilar.bul_id(kullanici_id)
        if kullanici is None:
            raise BulunamadiHatasi("Kullanıcı bulunamadı.")
        return kullanici.genel_bilgi()

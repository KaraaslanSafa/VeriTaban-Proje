"""Misafir kaydı (kayıt olma) iş mantığı."""
from werkzeug.security import generate_password_hash

from repositories.kayit_repository import KayitRepository
from utils.dogrulama import (dogum_tarihi_coz, eposta_coz, kimlik_no_coz, opsiyonel_telefon,
                             parola_kontrol, zorunlu_metin)


class KayitService:
    def __init__(self, kayit_repo=None):
        self._kayitlar = kayit_repo or KayitRepository()

    def misafir_kaydi(self, veri):
        """Yeni misafir ve giriş hesabı oluşturur. Kullanıcı adı e-posta adresidir.
        Gövde: ad, soyad, tc_pasaport_no, eposta, parola, telefon (ops.), dogum_tarihi (ops.)"""
        ad = zorunlu_metin(veri.get("ad"), "ad", 50)
        soyad = zorunlu_metin(veri.get("soyad"), "soyad", 50)
        tc_pasaport_no = kimlik_no_coz(veri.get("tc_pasaport_no"))
        eposta = eposta_coz(veri.get("eposta"))
        telefon = opsiyonel_telefon(veri.get("telefon"))
        dogum_tarihi = dogum_tarihi_coz(veri.get("dogum_tarihi"))
        parola = parola_kontrol(veri.get("parola"))

        sifre_hash = generate_password_hash(parola, method="pbkdf2:sha256")
        misafir_id, kullanici_id = self._kayitlar.kayit_ol(
            ad, soyad, tc_pasaport_no, telefon, eposta, dogum_tarihi, sifre_hash)
        return {
            "mesaj": "Kayıt oluşturuldu. Şimdi giriş yapabilirsiniz.",
            "kullanici": {
                "kullanici_id": kullanici_id,
                "kullanici_adi": eposta,
                "rol": "misafir",
                "misafir_id": misafir_id,
            },
        }

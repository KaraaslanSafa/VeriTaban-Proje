"""Personel yönetimi iş mantığı (yönetici)."""
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

from repositories.personel_repository import PersonelRepository
from utils.dogrulama import (bilinmeyen_alan_kontrol, eposta_coz, opsiyonel_tarih, parola_kontrol,
                             sinirli_tamsayi, zorunlu_metin)
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi

GOREVLER = ("resepsiyon", "kat_gorevlisi", "yonetici")
HESAP_ACILABILIR = ("resepsiyon", "yonetici")  # kat görevlisi sisteme giriş yapmaz
ALANLAR = ("ad", "soyad", "gorev", "ise_giris_tarihi")


def _gorev_coz(deger):
    if deger not in GOREVLER:
        raise UygulamaHatasi("'gorev' şunlardan biri olmalıdır: " + ", ".join(GOREVLER) + ".")
    return deger


def _ise_giris_coz(deger):
    tarih = opsiyonel_tarih(deger, "ise_giris_tarihi")
    if tarih is not None and not (date(1950, 1, 1) <= tarih <= date.today() + timedelta(days=365)):
        raise UygulamaHatasi("'ise_giris_tarihi' 1950 ile gelecek bir yıl arasında olmalıdır.")
    return tarih


def _hash(parola):
    return generate_password_hash(parola, method="pbkdf2:sha256")


class PersonelService:
    def __init__(self, personel_repo=None):
        self._personel = personel_repo or PersonelRepository()

    def _bul(self, personel_id):
        personel = self._personel.bul_id(personel_id)
        if personel is None:
            raise BulunamadiHatasi("Personel bulunamadı.")
        return personel

    def listele(self, filtreler):
        """?gorev=resepsiyon|kat_gorevlisi|yonetici &limit &offset"""
        gorev = filtreler.get("gorev")
        if gorev is not None:
            _gorev_coz(gorev)
        limit = sinirli_tamsayi(filtreler.get("limit"), "limit", 50, 1, 200)
        offset = sinirli_tamsayi(filtreler.get("offset"), "offset", 0, 0, 1_000_000)
        toplam, liste = self._personel.ara(gorev, limit, offset)
        return {"toplam": toplam, "limit": limit, "offset": offset,
                "personel": [p.sozluk() for p in liste]}

    def getir(self, personel_id):
        return self._bul(personel_id).sozluk()

    def ekle(self, veri):
        """Gövde: ad, soyad, gorev, ise_giris_tarihi (ops., varsayılan bugün),
        eposta + parola (ops., birlikte; yalnızca resepsiyon ve yönetici için giriş hesabı açar)"""
        ad = zorunlu_metin(veri.get("ad"), "ad", 50)
        soyad = zorunlu_metin(veri.get("soyad"), "soyad", 50)
        gorev = _gorev_coz(veri.get("gorev"))
        ise_giris = _ise_giris_coz(veri.get("ise_giris_tarihi")) or date.today()

        kullanici_adi = sifre_hash = None
        if veri.get("eposta") is not None or veri.get("parola") is not None:
            if gorev not in HESAP_ACILABILIR:
                raise UygulamaHatasi("Kat görevlisine giriş hesabı açılamaz.")
            if veri.get("eposta") is None or veri.get("parola") is None:
                raise UygulamaHatasi("Giriş hesabı için 'eposta' ve 'parola' birlikte verilmelidir.")
            kullanici_adi = eposta_coz(veri["eposta"])
            sifre_hash = _hash(parola_kontrol(veri["parola"]))

        personel_id = self._personel.ekle(ad, soyad, gorev, ise_giris, kullanici_adi, sifre_hash)
        return self.getir(personel_id)

    def guncelle(self, kullanici, personel_id, veri):
        """Gönderilen alanlar güncellenir: ad, soyad, gorev, ise_giris_tarihi.
        Görev değişirse giriş hesabının rolü de değişir."""
        personel = self._bul(personel_id)
        if not veri:
            raise UygulamaHatasi("Güncellenecek en az bir alan gönderin.")
        bilinmeyen_alan_kontrol(veri, ALANLAR)

        alanlar, yeni_rol = {}, None
        if "ad" in veri:
            alanlar["ad"] = zorunlu_metin(veri["ad"], "ad", 50)
        if "soyad" in veri:
            alanlar["soyad"] = zorunlu_metin(veri["soyad"], "soyad", 50)
        if "ise_giris_tarihi" in veri:
            tarih = _ise_giris_coz(veri["ise_giris_tarihi"])
            if tarih is None:
                raise UygulamaHatasi("'ise_giris_tarihi' zorunludur.")
            alanlar["ise_giris_tarihi"] = tarih
        if "gorev" in veri:
            gorev = _gorev_coz(veri["gorev"])
            if gorev != personel.gorev:
                if personel_id == kullanici["personel_id"]:
                    raise CakismaHatasi("Kendi görevinizi değiştiremezsiniz.")
                if personel.kullanici_adi is not None:
                    if gorev not in HESAP_ACILABILIR:
                        raise CakismaHatasi("Giriş hesabı olan personel kat görevlisi yapılamaz.")
                    if personel.gorev == "yonetici" and self._personel.diger_yonetici_sayisi(personel_id) == 0:
                        raise CakismaHatasi("Sistemdeki son yönetici başka göreve alınamaz.")
                    yeni_rol = gorev
                alanlar["gorev"] = gorev

        self._personel.guncelle(personel_id, alanlar, yeni_rol)
        return self.getir(personel_id)

    def hesap_ekle(self, personel_id, veri):
        """Giriş hesabı olmayan personele hesap açar. Gövde: eposta, parola"""
        personel = self._bul(personel_id)
        if personel.gorev not in HESAP_ACILABILIR:
            raise UygulamaHatasi("Kat görevlisine giriş hesabı açılamaz.")
        if personel.kullanici_adi is not None:
            raise CakismaHatasi("Bu personelin zaten bir giriş hesabı var.")
        eposta = eposta_coz(veri.get("eposta"))
        sifre_hash = _hash(parola_kontrol(veri.get("parola")))
        self._personel.hesap_ekle(personel_id, eposta, sifre_hash, personel.gorev)
        return self.getir(personel_id)

    def sil(self, kullanici, personel_id):
        """Personeli ve (varsa) giriş hesabını siler."""
        personel = self._bul(personel_id)
        if personel_id == kullanici["personel_id"]:
            raise CakismaHatasi("Kendi kaydınızı silemezsiniz.")
        if (personel.kullanici_adi is not None and personel.gorev == "yonetici"
                and self._personel.diger_yonetici_sayisi(personel_id) == 0):
            raise CakismaHatasi("Sistemdeki son yönetici silinemez.")
        if self._personel.islem_gecmisi_sayisi(personel_id) > 0:
            raise CakismaHatasi(
                "Check-in, check-out ya da temizlik kaydı olan personel silinemez (işlem geçmişi korunur).")
        self._personel.sil(personel_id)
        return {"mesaj": "Personel silindi.", "personel_id": personel_id}

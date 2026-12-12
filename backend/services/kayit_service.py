"""Misafir kaydı (kayıt olma) iş mantığı. İki adımlıdır: önce e-postaya kod gönderilir, sonra kayıt tamamlanır."""
import hmac
import secrets
from hashlib import sha256

from werkzeug.security import generate_password_hash

from config import Config
from repositories.dogrulama_repository import DogrulamaRepository
from repositories.kayit_repository import KayitRepository
from repositories.kullanici_repository import KullaniciRepository
from utils import eposta as eposta_araci
from utils.dogrulama import (dogum_tarihi_coz, eposta_coz, kimlik_no_coz, opsiyonel_telefon,
                             parola_kontrol, zorunlu_metin)
from utils.hatalar import CakismaHatasi, UygulamaHatasi


class KayitService:
    def __init__(self, kayit_repo=None, dogrulama_repo=None, kullanici_repo=None, gonder=None):
        self._kayitlar = kayit_repo or KayitRepository()
        self._dogrulama = dogrulama_repo or DogrulamaRepository()
        self._kullanicilar = kullanici_repo or KullaniciRepository()
        self._gonder = gonder or eposta_araci.gonder

    @staticmethod
    def _alanlari_coz(veri):
        return {
            "ad": zorunlu_metin(veri.get("ad"), "ad", 50),
            "soyad": zorunlu_metin(veri.get("soyad"), "soyad", 50),
            "tc_pasaport_no": kimlik_no_coz(veri.get("tc_pasaport_no")),
            "eposta": eposta_coz(veri.get("eposta")),
            "telefon": opsiyonel_telefon(veri.get("telefon")),
            "dogum_tarihi": dogum_tarihi_coz(veri.get("dogum_tarihi")),
            "parola": parola_kontrol(veri.get("parola")),
        }

    @staticmethod
    def _ozet(eposta, kod):
        return sha256((Config.JWT_SECRET_KEY + "|" + eposta + "|" + kod).encode("utf-8")).hexdigest()

    def kod_iste(self, veri):
        """Kayıt bilgilerini doğrular ve e-posta adresine 6 haneli kod gönderir.
        Hesap bu adımda oluşmaz; kod doğrulanınca misafir_kaydi() oluşturur."""
        a = self._alanlari_coz(veri)
        if self._kullanicilar.bul_kullanici_adi(a["eposta"]) is not None:
            raise CakismaHatasi("Bu e-posta adresi zaten kayıtlı.")

        son = self._dogrulama.son_kayit(a["eposta"])
        if son is not None and son["gecen_sn"] < Config.KOD_YENIDEN_GONDER_SN:
            kalan = Config.KOD_YENIDEN_GONDER_SN - son["gecen_sn"]
            raise UygulamaHatasi(f"Yeni kod istemek için {kalan} saniye bekleyin.", 429)

        kod = f"{secrets.randbelow(1_000_000):06d}"
        kayit_id = self._dogrulama.yeni_kod(a["eposta"], self._ozet(a["eposta"], kod), Config.KOD_GECERLILIK_DK)
        konu, metin, html = eposta_araci.dogrulama_maili(a["ad"], kod, Config.KOD_GECERLILIK_DK)
        try:
            self._gonder(a["eposta"], konu, metin, html)
        except Exception:
            self._dogrulama.sil(kayit_id)
            raise UygulamaHatasi("Doğrulama kodu e-posta ile gönderilemedi. Adresi kontrol edip tekrar deneyin.", 502)
        return {
            "mesaj": a["eposta"] + " adresine 6 haneli doğrulama kodu gönderildi.",
            "gecerlilik_dakika": Config.KOD_GECERLILIK_DK,
            "yeniden_gonder_saniye": Config.KOD_YENIDEN_GONDER_SN,
        }

    def _kodu_dogrula(self, eposta, kod):
        kod = str(kod or "").strip()
        if not (kod.isdigit() and len(kod) == 6):
            raise UygulamaHatasi("Doğrulama kodu 6 haneli bir sayı olmalıdır.")
        kayit = self._dogrulama.son_kayit(eposta)
        if kayit is None or kayit["kullanildi"]:
            raise UygulamaHatasi("Bu e-posta için doğrulama kodu istenmemiş. Önce kod isteyin.")
        if not kayit["gecerli"]:
            raise UygulamaHatasi("Kodun süresi dolmuş. Yeni kod isteyin.")
        if kayit["deneme_sayisi"] >= Config.KOD_EN_FAZLA_DENEME:
            raise UygulamaHatasi("Çok fazla hatalı deneme yapıldı. Yeni kod isteyin.", 429)
        if not hmac.compare_digest(kayit["kod_ozeti"], self._ozet(eposta, kod)):
            self._dogrulama.deneme_artir(kayit["dogrulama_id"])
            kalan = Config.KOD_EN_FAZLA_DENEME - kayit["deneme_sayisi"] - 1
            raise UygulamaHatasi(f"Doğrulama kodu hatalı. Kalan deneme hakkı: {kalan}.")
        return kayit["dogrulama_id"]

    def misafir_kaydi(self, veri):
        """Yeni misafir ve giriş hesabı oluşturur. Kullanıcı adı e-posta adresidir.
        Gövde: ad, soyad, tc_pasaport_no, eposta, parola, kod (e-postaya gelen 6 hane),
        telefon (ops.), dogum_tarihi (ops.)"""
        a = self._alanlari_coz(veri)
        dogrulama_id = None
        if Config.DOGRULAMA_KODU_ZORUNLU:
            dogrulama_id = self._kodu_dogrula(a["eposta"], veri.get("kod"))

        sifre_hash = generate_password_hash(a["parola"], method="pbkdf2:sha256")
        misafir_id, kullanici_id = self._kayitlar.kayit_ol(
            a["ad"], a["soyad"], a["tc_pasaport_no"], a["telefon"], a["eposta"], a["dogum_tarihi"], sifre_hash)
        if dogrulama_id is not None:
            self._dogrulama.kullanildi_yap(dogrulama_id)  # kod tek kullanımlıktır
        return {
            "mesaj": "Kayıt oluşturuldu. Şimdi giriş yapabilirsiniz.",
            "kullanici": {
                "kullanici_id": kullanici_id,
                "kullanici_adi": a["eposta"],
                "rol": "misafir",
                "misafir_id": misafir_id,
            },
        }

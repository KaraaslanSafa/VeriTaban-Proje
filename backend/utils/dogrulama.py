"""İstekten gelen değerleri (genelde metin) doğrulayıp doğru türe çeviren yardımcılar."""
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from utils.hatalar import UygulamaHatasi


def tarih_coz(deger, alan_adi):
    """'2026-11-23' biçimindeki metni date nesnesine çevirir."""
    if deger is None or str(deger).strip() == "":
        raise UygulamaHatasi(f"'{alan_adi}' tarihi zorunludur (biçim: YYYY-AA-GG).")
    try:
        return datetime.strptime(str(deger).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise UygulamaHatasi(
            f"'{alan_adi}' tarihi geçersiz. Biçim: YYYY-AA-GG (örnek: 2026-11-23).")


def pozitif_tamsayi(deger, alan_adi, zorunlu=False):
    """1 ve üzeri tam sayı bekler. Boşsa ve zorunlu değilse None döndürür."""
    if deger is None or str(deger).strip() == "":
        if zorunlu:
            raise UygulamaHatasi(f"'{alan_adi}' zorunludur.")
        return None
    try:
        sayi = int(str(deger).strip())
    except ValueError:
        raise UygulamaHatasi(f"'{alan_adi}' bir tam sayı olmalıdır.")
    if sayi < 1:
        raise UygulamaHatasi(f"'{alan_adi}' 1 veya daha büyük olmalıdır.")
    return sayi


def opsiyonel_tarih(deger, alan_adi):
    """Boşsa None, doluysa date döndürür (süzme parametreleri için)."""
    if deger is None or str(deger).strip() == "":
        return None
    return tarih_coz(deger, alan_adi)


def sinirli_tamsayi(deger, alan_adi, varsayilan, en_az, en_cok):
    """Belirli bir aralıkta tam sayı bekler (sayfalama için). Boşsa varsayılanı döndürür."""
    if deger is None or str(deger).strip() == "":
        return varsayilan
    try:
        sayi = int(str(deger).strip())
    except ValueError:
        raise UygulamaHatasi(f"'{alan_adi}' bir tam sayı olmalıdır.")
    if not en_az <= sayi <= en_cok:
        raise UygulamaHatasi(f"'{alan_adi}' {en_az} ile {en_cok} arasında olmalıdır.")
    return sayi


def pozitif_tutar(deger, alan_adi, en_cok=1_000_000):
    """0'dan büyük, en fazla 2 ondalıklı para tutarı bekler. Decimal döndürür."""
    if deger is None or isinstance(deger, bool) or str(deger).strip() == "":
        raise UygulamaHatasi(f"'{alan_adi}' zorunludur.")
    try:
        tutar = Decimal(str(deger).strip().replace(",", "."))
    except InvalidOperation:
        raise UygulamaHatasi(f"'{alan_adi}' bir sayı olmalıdır.")
    if not tutar.is_finite():
        raise UygulamaHatasi(f"'{alan_adi}' bir sayı olmalıdır.")
    if tutar <= 0:
        raise UygulamaHatasi(f"'{alan_adi}' 0'dan büyük olmalıdır.")
    if tutar != tutar.quantize(Decimal("0.01")):
        raise UygulamaHatasi(f"'{alan_adi}' en fazla 2 ondalık basamak içerebilir.")
    if tutar > en_cok:
        raise UygulamaHatasi(f"'{alan_adi}' en fazla {en_cok} olabilir.")
    return tutar


_EPOSTA = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
_TELEFON = re.compile(r"^\+?[0-9 ()\-]{7,20}$")
_KIMLIK_NO = re.compile(r"^[A-Za-z0-9]{5,20}$")


def zorunlu_metin(deger, alan_adi, en_cok):
    """Boş olmayan, en fazla en_cok karakterlik metin bekler. Baştaki/sondaki boşluklar atılır."""
    if isinstance(deger, (int, float)) and not isinstance(deger, bool):
        deger = str(deger)
    if not isinstance(deger, str) or deger.strip() == "":
        raise UygulamaHatasi(f"'{alan_adi}' zorunludur.")
    metin = deger.strip()
    if len(metin) > en_cok:
        raise UygulamaHatasi(f"'{alan_adi}' en fazla {en_cok} karakter olabilir.")
    return metin


def eposta_coz(deger, alan_adi="eposta"):
    """Geçerli e-posta bekler, küçük harfe çevirip döndürür."""
    metin = zorunlu_metin(deger, alan_adi, 100).lower()
    if not _EPOSTA.match(metin):
        raise UygulamaHatasi(f"'{alan_adi}' geçerli bir e-posta adresi olmalıdır.")
    return metin


def opsiyonel_telefon(deger, alan_adi="telefon"):
    """Boşsa None. Doluysa Türkiye cep/sabit numarası: 10 haneli, 0 ile başlamaz (5xx xxx xx xx).
    Boşluk, tire, parantez, başa 0 / 90 / +90 konulması kabul edilir; kaydedilen değer yalnızca 10 rakamdır."""
    if deger is None or str(deger).strip() == "":
        return None
    metin = str(deger).strip()
    if not re.fullmatch(r"\+?[0-9 ()\-]+", metin):
        raise UygulamaHatasi(f"'{alan_adi}' yalnızca rakam, boşluk, tire ve parantez içermelidir.")
    rakamlar = re.sub(r"\D", "", metin)
    if rakamlar.startswith("90") and len(rakamlar) == 12:
        rakamlar = rakamlar[2:]
    elif rakamlar.startswith("0") and len(rakamlar) == 11:
        rakamlar = rakamlar[1:]
    if len(rakamlar) != 10 or rakamlar.startswith("0"):
        raise UygulamaHatasi(
            f"'{alan_adi}' 10 haneli olmalıdır (başında 0 olmadan, örn. 555 444 33 22).")
    return rakamlar


def kimlik_no_coz(deger, alan_adi="tc_pasaport_no"):
    """Yalnızca rakamlardan oluşuyorsa TC kimlik numarasıdır: tam 11 hane, 0 ile başlamaz.
    Harf içeriyorsa pasaport numarası kabul edilir: 5-20 harf/rakam. Büyük harfe çevrilir."""
    metin = zorunlu_metin(deger, alan_adi, 20)
    if not _KIMLIK_NO.match(metin):
        raise UygulamaHatasi(f"'{alan_adi}' 5-20 karakterlik harf ve rakamlardan oluşmalıdır.")
    if metin.isdigit() and (len(metin) != 11 or metin.startswith("0")):
        raise UygulamaHatasi(
            f"'{alan_adi}' TC kimlik numarası olarak 11 haneli olmalı ve 0 ile başlamamalıdır. "
            "Yabancı misafirler pasaport numarasını (harf içeren) girebilir.")
    return metin.upper()


def dogum_tarihi_coz(deger, alan_adi="dogum_tarihi"):
    """Boşsa None; doluysa 1900'den sonra, bugünden önce bir tarih."""
    tarih = opsiyonel_tarih(deger, alan_adi)
    if tarih is not None and not (date(1900, 1, 1) <= tarih < date.today()):
        raise UygulamaHatasi(f"'{alan_adi}' 1900 ile bugün arasında olmalıdır.")
    return tarih


def parola_kontrol(deger, alan_adi="parola"):
    """En az 8 karakter, en az bir harf ve bir rakam."""
    if not isinstance(deger, str) or deger == "":
        raise UygulamaHatasi(f"'{alan_adi}' zorunludur.")
    if not 8 <= len(deger) <= 128:
        raise UygulamaHatasi(f"'{alan_adi}' 8 ile 128 karakter arasında olmalıdır.")
    if not (any(c.isalpha() for c in deger) and any(c.isdigit() for c in deger)):
        raise UygulamaHatasi(f"'{alan_adi}' en az bir harf ve bir rakam içermelidir.")
    return deger


def zorunlu_tamsayi(deger, alan_adi, en_az, en_cok):
    """Belirli aralıkta, boş bırakılamayan tam sayı (negatif olabilir)."""
    sayi = sinirli_tamsayi(deger, alan_adi, None, en_az, en_cok)
    if sayi is None:
        raise UygulamaHatasi(f"'{alan_adi}' zorunludur.")
    return sayi


def opsiyonel_metin(deger, alan_adi, en_cok):
    """Boşsa None, doluysa en fazla en_cok karakterlik metin."""
    if deger is None or (isinstance(deger, str) and deger.strip() == ""):
        return None
    return zorunlu_metin(deger, alan_adi, en_cok)


def bilinmeyen_alan_kontrol(veri, izinli):
    """Güncelleme isteğinde yazım hatası olan alan adlarını yakalar."""
    bilinmeyen = [k for k in veri if k not in izinli]
    if bilinmeyen:
        raise UygulamaHatasi("Bilinmeyen alan: " + ", ".join(bilinmeyen)
                             + ". İzin verilenler: " + ", ".join(izinli) + ".")

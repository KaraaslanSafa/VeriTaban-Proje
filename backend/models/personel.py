"""Personel tablosunun Entity sınıfı (varsa giriş hesabının kullanıcı adıyla birlikte)."""
from dataclasses import asdict, dataclass
from datetime import date
from typing import Optional


@dataclass
class Personel:
    personel_id: int
    ad: str
    soyad: str
    gorev: str
    ise_giris_tarihi: Optional[date] = None
    kullanici_adi: Optional[str] = None  # giriş hesabı varsa e-posta adresi

    @classmethod
    def satirdan(cls, satir):
        return cls(
            personel_id=satir["personel_id"],
            ad=satir["ad"],
            soyad=satir["soyad"],
            gorev=satir["gorev"],
            ise_giris_tarihi=satir.get("ise_giris_tarihi"),
            kullanici_adi=satir.get("kullanici_adi"),
        )

    def sozluk(self):
        return asdict(self)

"""Personel tablosunun Entity sınıfı."""
from dataclasses import asdict, dataclass


@dataclass
class Personel:
    personel_id: int
    ad: str
    soyad: str
    gorev: str

    @classmethod
    def satirdan(cls, satir):
        return cls(
            personel_id=satir["personel_id"],
            ad=satir["ad"],
            soyad=satir["soyad"],
            gorev=satir["gorev"],
        )

    def sozluk(self):
        return asdict(self)

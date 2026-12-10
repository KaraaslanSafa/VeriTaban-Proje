"""SezonFiyati tablosunun Entity sınıfı (oda tipi adıyla birlikte)."""
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal


@dataclass
class SezonFiyati:
    sezon_id: int
    tip_id: int
    tip_adi: str
    baslangic_tarihi: date
    bitis_tarihi: date   # bu gün dahil
    gecelik_fiyat: Decimal

    @classmethod
    def satirdan(cls, satir):
        return cls(
            sezon_id=satir["sezon_id"],
            tip_id=satir["tip_id"],
            tip_adi=satir["tip_adi"],
            baslangic_tarihi=satir["baslangic_tarihi"],
            bitis_tarihi=satir["bitis_tarihi"],
            gecelik_fiyat=satir["gecelik_fiyat"],
        )

    def sozluk(self):
        return asdict(self)

"""Odeme tablosunun Entity sınıfı."""
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class Odeme:
    odeme_id: int
    konaklama_id: int
    tutar: Decimal
    odeme_turu: str
    tarih: datetime

    @classmethod
    def satirdan(cls, satir):
        return cls(
            odeme_id=satir["odeme_id"],
            konaklama_id=satir["konaklama_id"],
            tutar=satir["tutar"],
            odeme_turu=satir["odeme_turu"],
            tarih=satir["tarih"],
        )

    def sozluk(self):
        return asdict(self)

"""vw_oda_durum görünümünün bir satırı: odanın güncel durumu ve son temizlik tarihi."""
from dataclasses import asdict, dataclass
from datetime import date
from typing import Optional


@dataclass
class OdaDurum:
    oda_id: int
    oda_no: str
    kat: int
    tip_adi: str
    durum: str
    son_temizlik_tarihi: Optional[date]

    @classmethod
    def satirdan(cls, satir):
        return cls(
            oda_id=satir["oda_id"],
            oda_no=satir["oda_no"],
            kat=satir["kat"],
            tip_adi=satir["tip_adi"],
            durum=satir["durum"],
            son_temizlik_tarihi=satir["son_temizlik_tarihi"],
        )

    def sozluk(self):
        return asdict(self)

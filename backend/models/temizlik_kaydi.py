"""TemizlikKaydi tablosunun Entity sınıfı (oda ve personel bilgisiyle birlikte)."""
from dataclasses import asdict, dataclass
from datetime import date
from typing import Optional


@dataclass
class TemizlikKaydi:
    temizlik_id: int
    oda_id: int
    oda_no: str
    oda_durum: str
    personel_id: Optional[int]
    personel_adi: Optional[str]
    tarih: date
    durum: str  # 'bekliyor' veya 'tamamlandi'

    @classmethod
    def satirdan(cls, satir):
        return cls(
            temizlik_id=satir["temizlik_id"],
            oda_id=satir["oda_id"],
            oda_no=satir["oda_no"],
            oda_durum=satir["oda_durum"],
            personel_id=satir["personel_id"],
            personel_adi=satir["personel_adi"],
            tarih=satir["tarih"],
            durum=satir["durum"],
        )

    def sozluk(self):
        return asdict(self)

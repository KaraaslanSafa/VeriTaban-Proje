"""EkHizmet tablosunun Entity sınıfı (oda servisi, kahvaltı, çamaşır vb.)."""
from dataclasses import asdict, dataclass
from decimal import Decimal


@dataclass
class EkHizmet:
    hizmet_id: int
    hizmet_adi: str
    birim_fiyat: Decimal

    @classmethod
    def satirdan(cls, satir):
        return cls(
            hizmet_id=satir["hizmet_id"],
            hizmet_adi=satir["hizmet_adi"],
            birim_fiyat=satir["birim_fiyat"],
        )

    def sozluk(self):
        return asdict(self)

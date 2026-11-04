"""KonaklamaHizmeti tablosunun Entity sınıfı (bir konaklamaya eklenen hizmet satırı)."""
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class KonaklamaHizmeti:
    kh_id: int
    konaklama_id: int
    hizmet_id: int
    hizmet_adi: str
    adet: int
    birim_fiyat: Decimal  # satış anındaki fiyat
    tutar: Decimal        # adet x birim_fiyat
    tarih: datetime

    @classmethod
    def satirdan(cls, satir):
        return cls(
            kh_id=satir["kh_id"],
            konaklama_id=satir["konaklama_id"],
            hizmet_id=satir["hizmet_id"],
            hizmet_adi=satir["hizmet_adi"],
            adet=satir["adet"],
            birim_fiyat=satir["birim_fiyat"],
            tutar=satir["tutar"],
            tarih=satir["tarih"],
        )

    def sozluk(self):
        return asdict(self)

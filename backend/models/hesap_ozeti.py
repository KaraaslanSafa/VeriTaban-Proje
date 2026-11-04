"""sp_konaklama_tutari prosedürünün sonucu: bir konaklamanın hesap özeti."""
from dataclasses import asdict, dataclass
from decimal import Decimal


@dataclass
class HesapOzeti:
    konaklama_id: int
    oda_tutari: Decimal
    hizmet_tutari: Decimal
    toplam_tutar: Decimal
    odenen_tutar: Decimal
    kalan_tutar: Decimal

    @classmethod
    def satirdan(cls, satir):
        return cls(
            konaklama_id=satir["konaklama_id"],
            oda_tutari=satir["oda_tutari"],
            hizmet_tutari=satir["hizmet_tutari"],
            toplam_tutar=satir["toplam_tutar"],
            odenen_tutar=satir["odenen_tutar"],
            kalan_tutar=satir["kalan_tutar"],
        )

    def sozluk(self):
        return asdict(self)

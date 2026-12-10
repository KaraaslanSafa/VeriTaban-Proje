"""sp_aylik_rapor prosedürünün sonucu: bir ayın doluluk ve gelir özeti."""
from dataclasses import asdict, dataclass
from decimal import Decimal


@dataclass
class AylikRapor:
    yil: int
    ay: int
    toplam_oda: int
    mumkun_oda_gecesi: int
    dolu_oda_gecesi: int
    doluluk_orani: Decimal  # yüzde
    gelir: Decimal

    @classmethod
    def satirdan(cls, satir):
        return cls(
            yil=satir["yil"],
            ay=satir["ay"],
            toplam_oda=satir["toplam_oda"],
            mumkun_oda_gecesi=satir["mumkun_oda_gecesi"],
            dolu_oda_gecesi=satir["dolu_oda_gecesi"],
            doluluk_orani=satir["doluluk_orani"],
            gelir=satir["gelir"],
        )

    def sozluk(self):
        return asdict(self)

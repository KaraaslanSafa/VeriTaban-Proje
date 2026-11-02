"""Konaklama tablosunun Entity sınıfı (oda ve misafir bilgisiyle birlikte)."""
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Konaklama:
    konaklama_id: int
    rezervasyon_id: int
    oda_id: int
    oda_no: str
    misafir_id: int
    misafir_adi: str
    gercek_giris: datetime
    gercek_cikis: Optional[datetime]
    personel_id: int
    cikis_personel_id: Optional[int]

    @classmethod
    def satirdan(cls, satir):
        return cls(
            konaklama_id=satir["konaklama_id"],
            rezervasyon_id=satir["rezervasyon_id"],
            oda_id=satir["oda_id"],
            oda_no=satir["oda_no"],
            misafir_id=satir["misafir_id"],
            misafir_adi=satir["misafir_adi"],
            gercek_giris=satir["gercek_giris"],
            gercek_cikis=satir["gercek_cikis"],
            personel_id=satir["personel_id"],
            cikis_personel_id=satir["cikis_personel_id"],
        )

    def sozluk(self):
        return asdict(self)

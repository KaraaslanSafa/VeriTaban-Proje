"""vw_bugun_giris_cikis görünümünün bir satırı: bugün giriş ya da çıkış yapacak misafir."""
from dataclasses import asdict, dataclass
from datetime import date
from typing import Optional


@dataclass
class BugunHareket:
    islem_turu: str            # 'GIRIS' veya 'CIKIS'
    rezervasyon_id: int
    konaklama_id: Optional[int]  # girişte henüz yok
    misafir: str
    telefon: Optional[str]
    oda_no: str
    giris_tarihi: date
    cikis_tarihi: date

    @classmethod
    def satirdan(cls, satir):
        return cls(
            islem_turu=satir["islem_turu"],
            rezervasyon_id=satir["rezervasyon_id"],
            konaklama_id=satir["konaklama_id"],
            misafir=satir["misafir"],
            telefon=satir["telefon"],
            oda_no=satir["oda_no"],
            giris_tarihi=satir["giris_tarihi"],
            cikis_tarihi=satir["cikis_tarihi"],
        )

    def sozluk(self):
        return asdict(self)

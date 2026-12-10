"""IslemLog tablosunun Entity sınıfı (trigger'ların yazdığı denetim kayıtları)."""
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Optional


def _json_coz(deger):
    """MySQL JSON sütunu sürücüye göre metin ya da bytes gelebilir; Python nesnesine çevirir."""
    if deger is None:
        return None
    if isinstance(deger, (bytes, bytearray)):
        deger = deger.decode("utf-8")
    if isinstance(deger, str):
        return json.loads(deger)
    return deger


@dataclass
class IslemLog:
    log_id: int
    tablo_adi: str
    islem_turu: str            # INSERT, UPDATE veya DELETE
    kayit_id: int
    eski_deger: Optional[dict]
    yeni_deger: Optional[dict]
    islem_zamani: datetime
    db_kullanici: str

    @classmethod
    def satirdan(cls, satir):
        return cls(
            log_id=satir["log_id"],
            tablo_adi=satir["tablo_adi"],
            islem_turu=satir["islem_turu"],
            kayit_id=satir["kayit_id"],
            eski_deger=_json_coz(satir["eski_deger"]),
            yeni_deger=_json_coz(satir["yeni_deger"]),
            islem_zamani=satir["islem_zamani"],
            db_kullanici=satir["db_kullanici"],
        )

    def sozluk(self):
        return asdict(self)

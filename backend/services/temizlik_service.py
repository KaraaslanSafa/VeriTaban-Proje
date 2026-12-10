"""Oda temizliği iş mantığı."""
from repositories.personel_repository import PersonelRepository
from repositories.temizlik_repository import TemizlikRepository
from utils.dogrulama import pozitif_tamsayi, sinirli_tamsayi
from utils.hatalar import BulunamadiHatasi, CakismaHatasi, UygulamaHatasi

TEMIZLIK_DURUMLARI = ("bekliyor", "tamamlandi")


class TemizlikService:
    def __init__(self, temizlik_repo=None, personel_repo=None):
        self._temizlik = temizlik_repo or TemizlikRepository()
        self._personel = personel_repo or PersonelRepository()

    def listele(self, filtreler):
        """?durum=bekliyor|tamamlandi &oda_id=14 &limit=50 &offset=0"""
        durum = filtreler.get("durum")
        if durum is not None and durum not in TEMIZLIK_DURUMLARI:
            raise UygulamaHatasi("'durum' şunlardan biri olmalıdır: " + ", ".join(TEMIZLIK_DURUMLARI) + ".")
        oda_id = pozitif_tamsayi(filtreler.get("oda_id"), "oda_id")
        limit = sinirli_tamsayi(filtreler.get("limit"), "limit", 50, 1, 200)
        offset = sinirli_tamsayi(filtreler.get("offset"), "offset", 0, 0, 1_000_000)

        toplam, liste = self._temizlik.ara(durum, oda_id, limit, offset)
        return {"toplam": toplam, "limit": limit, "offset": offset,
                "temizlik_kayitlari": [k.sozluk() for k in liste]}

    def gorevliler(self):
        """Temizliği atanabilecek kat görevlileri."""
        liste = self._personel.kat_gorevlileri()
        return {"gorevli_sayisi": len(liste), "gorevliler": [p.sozluk() for p in liste]}

    def tamamla(self, temizlik_id, veri):
        """Temizliği tamamlar; oda trigger ile tekrar 'bos' olur.
        Gövde (isteğe bağlı): {"personel_id": 7}  (temizliği yapan kat görevlisi)"""
        personel_id = pozitif_tamsayi(veri.get("personel_id"), "personel_id")

        kayit = self._temizlik.bul_id(temizlik_id)
        if kayit is None:
            raise BulunamadiHatasi("Temizlik kaydı bulunamadı.")
        if kayit.durum == "tamamlandi":
            raise CakismaHatasi("Bu temizlik zaten tamamlanmış.")

        if personel_id is not None:
            personel = self._personel.bul_id(personel_id)
            if personel is None:
                raise BulunamadiHatasi("Personel bulunamadı.")
            if personel.gorev != "kat_gorevlisi":
                raise UygulamaHatasi("Temizliği yalnızca kat görevlisi yapabilir.")

        if self._temizlik.tamamla(temizlik_id, personel_id) == 0:
            # İki istek aynı anda geldiyse ikincisi buraya düşer
            raise CakismaHatasi("Bu temizlik zaten tamamlanmış.")
        return self._temizlik.bul_id(temizlik_id).sozluk()

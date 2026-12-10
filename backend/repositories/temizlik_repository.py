"""TemizlikKaydi tablosuna erişim. Odanın tekrar 'bos' olmasını trigger yapar."""
from models.temizlik_kaydi import TemizlikKaydi
from repositories.base_repository import BaseRepository


class TemizlikRepository(BaseRepository):
    _SECIM = (
        "SELECT t.temizlik_id, t.oda_id, o.oda_no, o.durum AS oda_durum, t.personel_id, "
        "CONCAT(p.ad, ' ', p.soyad) AS personel_adi, t.tarih, t.durum "
        "FROM TemizlikKaydi t "
        "JOIN Oda o ON o.oda_id = t.oda_id "
        "LEFT JOIN Personel p ON p.personel_id = t.personel_id"
    )

    def bul_id(self, temizlik_id):
        satir = self._bir(self._SECIM + " WHERE t.temizlik_id = %s", (temizlik_id,))
        return TemizlikKaydi.satirdan(satir) if satir else None

    def ara(self, durum=None, oda_id=None, limit=50, offset=0):
        """(toplam_kayit, liste) döndürür. Bekleyenler en eskiden başlar."""
        kosullar, parametreler = [], []
        if durum is not None:
            kosullar.append("t.durum = %s")
            parametreler.append(durum)
        if oda_id is not None:
            kosullar.append("t.oda_id = %s")
            parametreler.append(oda_id)
        nerede = (" WHERE " + " AND ".join(kosullar)) if kosullar else ""

        toplam = self._bir("SELECT COUNT(*) AS n FROM TemizlikKaydi t" + nerede, parametreler)["n"]
        satirlar = self._tum(
            self._SECIM + nerede + " ORDER BY t.tarih, t.temizlik_id LIMIT %s OFFSET %s",
            parametreler + [limit, offset])
        return toplam, [TemizlikKaydi.satirdan(s) for s in satirlar]

    def tamamla(self, temizlik_id, personel_id=None):
        """Kaydı 'tamamlandi' yapar; etkilenen satır sayısını döndürür (0: zaten tamamlanmış).
        Güncellemeden sonra trg_temizlik_tamamlandi odayı 'temizlikte' ise 'bos' yapar."""
        _, etkilenen = self._calistir(
            "UPDATE TemizlikKaydi SET durum = 'tamamlandi', "
            "personel_id = COALESCE(%s, personel_id) "
            "WHERE temizlik_id = %s AND durum = 'bekliyor'",
            (personel_id, temizlik_id))
        return etkilenen

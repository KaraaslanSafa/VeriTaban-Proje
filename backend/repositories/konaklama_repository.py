"""Konaklama tablosuna erişim. Check-in işlemi sp_checkin prosedürüyle yapılır."""
from models.hesap_ozeti import HesapOzeti
from models.konaklama import Konaklama
from repositories.base_repository import BaseRepository


class KonaklamaRepository(BaseRepository):
    _SECIM = (
        "SELECT k.*, r.oda_id, o.oda_no, r.misafir_id, CONCAT(m.ad, ' ', m.soyad) AS misafir_adi "
        "FROM Konaklama k "
        "JOIN Rezervasyon r ON r.rezervasyon_id = k.rezervasyon_id "
        "JOIN Oda o ON o.oda_id = r.oda_id "
        "JOIN Misafir m ON m.misafir_id = r.misafir_id"
    )

    def check_in(self, rezervasyon_id, personel_id):
        """sp_checkin prosedürünü çağırır; oluşan konaklama_id'yi döndürür.
        Prosedür kendi transaction'ını yönetir, oda durumunu trigger 'dolu' yapar."""
        cikis, _ = self._prosedur("sp_checkin", (rezervasyon_id, personel_id, 0))
        return cikis[2]  # üçüncü parametre OUT: p_konaklama_id

    def check_out(self, konaklama_id, personel_id, odeme_turu, test_hata=False):
        """sp_checkout prosedürünü çağırır; ödenecek tutarı döndürür.
        Prosedür tek transaction'dır: konaklamayı kapatır, tutarı hesaplar, ödemeyi yazar.
        Herhangi bir adım hata verirse tümü ROLLBACK ile geri alınır."""
        cikis, _ = self._prosedur(
            "sp_checkout", (konaklama_id, personel_id, odeme_turu, 1 if test_hata else 0, 0))
        return cikis[4]  # beşinci parametre OUT: p_odenecek

    def bul_id(self, konaklama_id):
        satir = self._bir(self._SECIM + " WHERE k.konaklama_id = %s", (konaklama_id,))
        return Konaklama.satirdan(satir) if satir else None

    def ara(self, acik=None, limit=50, offset=0, misafir_id=None):
        """acik=True: henüz çıkış yapmamış (içerideki) misafirler, False: çıkış yapmış,
        None: hepsi. misafir_id verilirse yalnızca o misafirin konaklamaları.
        (toplam_kayit, liste) döndürür."""
        kosullar, parametreler = [], []
        if acik is True:
            kosullar.append("k.gercek_cikis IS NULL")
        elif acik is False:
            kosullar.append("k.gercek_cikis IS NOT NULL")
        if misafir_id is not None:
            kosullar.append("r.misafir_id = %s")
            parametreler.append(misafir_id)
        nerede = (" WHERE " + " AND ".join(kosullar)) if kosullar else ""

        toplam = self._bir(
            "SELECT COUNT(*) AS n FROM Konaklama k "
            "JOIN Rezervasyon r ON r.rezervasyon_id = k.rezervasyon_id" + nerede,
            parametreler)["n"]
        satirlar = self._tum(
            self._SECIM + nerede + " ORDER BY k.gercek_giris DESC, k.konaklama_id DESC LIMIT %s OFFSET %s",
            parametreler + [limit, offset])
        return toplam, [Konaklama.satirdan(s) for s in satirlar]

    def hesap_ozeti(self, konaklama_id):
        """sp_konaklama_tutari: oda tutarı (sezon fiyatlı) + hizmetler - ödemeler."""
        _, kumeler = self._prosedur("sp_konaklama_tutari", (konaklama_id,))
        return HesapOzeti.satirdan(kumeler[0][0])

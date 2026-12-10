"""Tüm repository sınıflarının ortak tabanı. SQL çalıştırma ayrıntıları burada toplanır.

Sorgular her zaman parametreli (%s) çalıştırılır, böylece SQL injection oluşmaz.
"""
import mysql.connector

from database import baglanti_al
from utils.hatalar import CakismaHatasi


class BaseRepository:
    def _tum(self, sql, parametreler=None):
        """Tüm satırları sözlük listesi olarak döndürür."""
        baglanti = baglanti_al()
        try:
            imlec = baglanti.cursor(dictionary=True)
            imlec.execute(sql, parametreler or ())
            return imlec.fetchall()
        finally:
            baglanti.close()

    def _bir(self, sql, parametreler=None):
        """İlk satırı sözlük olarak döndürür, yoksa None."""
        satirlar = self._tum(sql, parametreler)
        return satirlar[0] if satirlar else None

    def _calistir(self, sql, parametreler=None):
        """INSERT/UPDATE/DELETE çalıştırır. (eklenen_id, etkilenen_satir) döndürür."""
        baglanti = baglanti_al()
        try:
            imlec = baglanti.cursor()
            imlec.execute(sql, parametreler or ())
            return imlec.lastrowid, imlec.rowcount
        finally:
            baglanti.close()

    def _benzersiz_calistir(self, sql, parametreler, cakisma_mesaji):
        """_calistir gibi çalışır; benzersiz (UNIQUE) kısıt ihlali olursa 409 hatası verir."""
        try:
            return self._calistir(sql, parametreler)
        except mysql.connector.IntegrityError as hata:
            if hata.errno == 1062:
                raise CakismaHatasi(cakisma_mesaji)
            raise

    def _islem(self, is_fonksiyonu, cakisma_mesaji="Bu kayıt zaten var."):
        """Birden çok SQL'i tek transaction'da çalıştırır. is_fonksiyonu(imlec) bir değer döndürebilir.
        Herhangi bir adım hata verirse tümü geri alınır (ROLLBACK)."""
        baglanti = baglanti_al()
        try:
            imlec = baglanti.cursor()
            baglanti.start_transaction()
            try:
                sonuc = is_fonksiyonu(imlec)
                baglanti.commit()
                return sonuc
            except mysql.connector.IntegrityError as hata:
                baglanti.rollback()
                if hata.errno == 1062:
                    raise CakismaHatasi(cakisma_mesaji)
                raise
            except Exception:
                baglanti.rollback()
                raise
        finally:
            baglanti.close()

    def _guncelle(self, tablo, id_sutunu, kayit_id, alanlar, izinli_sutunlar, cakisma_mesaji):
        """Yalnızca izinli sütunları günceller. Tablo ve sütun adları koddan gelir, istekten asla."""
        sutunlar = [s for s in alanlar if s in izinli_sutunlar]
        if not sutunlar:
            return 0
        sql = ("UPDATE " + tablo + " SET " + ", ".join(s + " = %s" for s in sutunlar)
               + " WHERE " + id_sutunu + " = %s")
        _, etkilenen = self._benzersiz_calistir(
            sql, [alanlar[s] for s in sutunlar] + [kayit_id], cakisma_mesaji)
        return etkilenen

    def _prosedur(self, ad, parametreler=()):
        """Stored procedure çağırır.

        Döndürür: (cikis_parametreleri, sonuc_kumeleri)
          cikis_parametreleri: OUT parametrelerin son değerleri (tuple)
          sonuc_kumeleri: procedure içindeki her SELECT için sözlük listesi
        """
        baglanti = baglanti_al()
        try:
            imlec = baglanti.cursor()
            cikis = imlec.callproc(ad, list(parametreler))
            kumeler = []
            for sonuc in imlec.stored_results():
                sutunlar = sonuc.column_names
                kumeler.append([dict(zip(sutunlar, satir)) for satir in sonuc.fetchall()])
            return cikis, kumeler
        finally:
            baglanti.close()

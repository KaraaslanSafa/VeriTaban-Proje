"""E-posta doğrulama kodları. Kodun kendisi saklanmaz, yalnızca özeti (hash) saklanır."""
from repositories.base_repository import BaseRepository

_TABLO = """
CREATE TABLE IF NOT EXISTS EpostaDogrulama (
    dogrulama_id   INT AUTO_INCREMENT PRIMARY KEY,
    eposta         VARCHAR(100) NOT NULL,
    kod_ozeti      CHAR(64)     NOT NULL,
    olusturma      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    son_kullanma   DATETIME     NOT NULL,
    deneme_sayisi  INT          NOT NULL DEFAULT 0,
    kullanildi     TINYINT(1)   NOT NULL DEFAULT 0,
    INDEX idx_dogrulama_eposta (eposta)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""


class DogrulamaRepository(BaseRepository):
    _hazir = False

    def _tabloyu_hazirla(self):
        if not DogrulamaRepository._hazir:
            self._calistir(_TABLO)
            DogrulamaRepository._hazir = True

    def yeni_kod(self, eposta, kod_ozeti, gecerlilik_dk):
        """Aynı e-postanın eski kodlarını siler, yenisini ekler."""
        self._tabloyu_hazirla()
        self._calistir("DELETE FROM EpostaDogrulama WHERE eposta = %s", (eposta,))
        yeni_id, _ = self._calistir(
            "INSERT INTO EpostaDogrulama (eposta, kod_ozeti, son_kullanma) "
            "VALUES (%s, %s, DATE_ADD(NOW(), INTERVAL %s MINUTE))", (eposta, kod_ozeti, gecerlilik_dk))
        return yeni_id

    def sil(self, dogrulama_id):
        self._calistir("DELETE FROM EpostaDogrulama WHERE dogrulama_id = %s", (dogrulama_id,))

    def son_kayit(self, eposta):
        """En son kod kaydı; kaç saniye önce oluşturulduğu ve hâlâ geçerli olup olmadığı ile birlikte."""
        self._tabloyu_hazirla()
        return self._bir(
            "SELECT dogrulama_id, kod_ozeti, deneme_sayisi, kullanildi, "
            "TIMESTAMPDIFF(SECOND, olusturma, NOW()) AS gecen_sn, (son_kullanma > NOW()) AS gecerli "
            "FROM EpostaDogrulama WHERE eposta = %s ORDER BY dogrulama_id DESC LIMIT 1", (eposta,))

    def deneme_artir(self, dogrulama_id):
        self._calistir("UPDATE EpostaDogrulama SET deneme_sayisi = deneme_sayisi + 1 WHERE dogrulama_id = %s", (dogrulama_id,))

    def kullanildi_yap(self, dogrulama_id):
        self._calistir("UPDATE EpostaDogrulama SET kullanildi = 1 WHERE dogrulama_id = %s", (dogrulama_id,))

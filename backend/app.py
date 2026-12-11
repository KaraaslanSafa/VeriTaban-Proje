"""Flask uygulamasının giriş noktası.

Çalıştırma (proje kök klasöründen):
    python backend/app.py
"""
import os
import re

import mysql.connector
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from controllers.auth_controller import auth_bp
from controllers.ek_hizmet_controller import ek_hizmet_bp
from controllers.hesap_controller import hesap_bp
from controllers.islem_log_controller import islem_log_bp
from controllers.konaklama_controller import konaklama_bp
from controllers.konaklama_hizmeti_controller import konaklama_hizmeti_bp
from controllers.misafir_controller import misafir_bp
from controllers.misafir_konaklama_controller import misafir_konaklama_bp
from controllers.oda_controller import oda_bp
from controllers.oda_tipi_controller import oda_tipi_bp
from controllers.personel_controller import personel_bp
from controllers.rapor_controller import rapor_bp
from controllers.rezervasyon_controller import rezervasyon_bp
from controllers.sezon_fiyati_controller import sezon_fiyati_bp
from controllers.temizlik_controller import temizlik_bp
from utils.hatalar import UygulamaHatasi
from utils.json_saglayici import OtelJSONSaglayici


def create_app():
    # Frontend (düz HTML/JS) aynı sunucudan sunulur: http://127.0.0.1:5000
    frontend_klasoru = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
    app = Flask(__name__, static_folder=frontend_klasoru, static_url_path="")
    app.config.from_object(Config)
    app.json = OtelJSONSaglayici(app)
    CORS(app)

    jwt = JWTManager(app)
    _jwt_mesajlarini_ayarla(jwt)

    app.register_blueprint(auth_bp)
    app.register_blueprint(oda_bp)
    app.register_blueprint(oda_tipi_bp)
    app.register_blueprint(rezervasyon_bp)
    app.register_blueprint(konaklama_bp)
    app.register_blueprint(ek_hizmet_bp)
    app.register_blueprint(konaklama_hizmeti_bp)
    app.register_blueprint(hesap_bp)
    app.register_blueprint(rapor_bp)
    app.register_blueprint(islem_log_bp)
    app.register_blueprint(temizlik_bp)
    app.register_blueprint(misafir_bp)
    app.register_blueprint(misafir_konaklama_bp)
    app.register_blueprint(sezon_fiyati_bp)
    app.register_blueprint(personel_bp)
    # Yeni controller'lar buraya eklenecek.

    @app.after_request
    def utf8_karakter_kumesi(yanit):
        # Karakter kümesi belirtilmezse bazı istemciler (örn. Windows PowerShell)
        # Türkçe karakterleri bozuk gösterir.
        if yanit.mimetype == "application/json":
            yanit.headers["Content-Type"] = "application/json; charset=utf-8"
        return yanit

    @app.get("/")
    def ana_sayfa():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/api/saglik")
    def saglik():
        return jsonify({"durum": "calisiyor"})

    _hata_yoneticilerini_kaydet(app)
    return app


def _jwt_mesajlarini_ayarla(jwt):
    @jwt.unauthorized_loader
    def token_yok(neden):
        return jsonify({"hata": "Giriş yapmanız gerekiyor (Authorization: Bearer <token>)."}), 401

    @jwt.invalid_token_loader
    def token_gecersiz(neden):
        return jsonify({"hata": "Geçersiz token."}), 401

    @jwt.expired_token_loader
    def token_suresi_doldu(baslik, veri):
        return jsonify({"hata": "Oturum süresi doldu, tekrar giriş yapın."}), 401


def _hata_yoneticilerini_kaydet(app):
    @app.errorhandler(UygulamaHatasi)
    def uygulama_hatasi(hata):
        return jsonify({"hata": hata.mesaj}), hata.durum_kodu

    @app.errorhandler(mysql.connector.Error)
    def veritabani_hatasi(hata):
        # SIGNAL SQLSTATE '45000' ile trigger/procedure'lerin attığı iş kuralı hataları
        # (örn. "Bu oda seçilen tarihlerde zaten rezerve edilmiş.") kullanıcıya iletilir.
        hata_no = getattr(hata, "errno", None)
        if hata_no == 1644:
            mesaj = re.sub(r"^\d+ \(\w+\): ", "", str(hata))
            return jsonify({"hata": mesaj}), 409
        # Önceden kontrol edilmeyen bütünlük hataları (yedek güvenlik ağı)
        if hata_no == 1451:
            return jsonify({"hata": "Bu kayıt başka kayıtlarla ilişkili olduğu için silinemez."}), 409
        if hata_no == 1452:
            return jsonify({"hata": "İlişkili kayıt bulunamadı (geçersiz referans)."}), 400
        if hata_no == 1062:
            return jsonify({"hata": "Bu değer zaten kayıtlı."}), 409
        app.logger.exception("Veritabanı hatası")
        return jsonify({"hata": "Veritabanı hatası oluştu."}), 500

    @app.errorhandler(404)
    def bulunamadi(hata):
        return jsonify({"hata": "Böyle bir adres yok."}), 404

    @app.errorhandler(405)
    def metot_yok(hata):
        return jsonify({"hata": "Bu adres bu HTTP metodunu desteklemiyor."}), 405


app = create_app()

if __name__ == "__main__":
    if not Config.JWT_ANAHTAR_TANIMLI:
        print("UYARI: .env dosyasında JWT_SECRET_KEY yok. Geçici anahtar kullanılıyor, "
              "sunucu yeniden başlayınca girişler geçersiz olur.")
    app.run(debug=True, port=5000)

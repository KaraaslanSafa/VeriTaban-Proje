"""Uygulama ayarları. Değerler proje kökündeki .env dosyasından okunur."""
import os
import secrets
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

KOK_KLASOR = Path(__file__).resolve().parent.parent
load_dotenv(KOK_KLASOR / ".env")


class Config:
    # Veritabanı
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "otel_db")

    # JWT. Anahtar .env içinde JWT_SECRET_KEY olarak tanımlanmalı.
    # Tanımlı değilse her başlatmada rastgele üretilir (eski token'lar geçersiz olur).
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or secrets.token_hex(32)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    JWT_ANAHTAR_TANIMLI = bool(os.getenv("JWT_SECRET_KEY"))

    # E-posta (SMTP). SMTP_USER ve SMTP_PASSWORD boşsa gerçek mail gönderilmez,
    # mail içeriği terminale yazılır (simülasyon). Gmail için "uygulama şifresi" kullanın.
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "").replace(" ", "")
    SMTP_GONDEREN_ADI = os.getenv("SMTP_GONDEREN_ADI", "Otel Rezervasyon Sistemi")
    EPOSTA_AKTIF = bool(os.getenv("SMTP_USER") and os.getenv("SMTP_PASSWORD"))

    # Kayıtta e-posta doğrulama kodu. 0 yapılırsa /api/auth/kayit kodsuz çalışır (yalnızca Postman testi için).
    DOGRULAMA_KODU_ZORUNLU = os.getenv("DOGRULAMA_KODU_ZORUNLU", "1") != "0"
    KOD_GECERLILIK_DK = 10
    KOD_YENIDEN_GONDER_SN = 60
    KOD_EN_FAZLA_DENEME = 5

"""Giriş uç noktaları. Controller sadece isteği alır, servise iletir, cevabı döndürür."""
from flask import Blueprint, jsonify, request

from services.auth_service import AuthService
from services.kayit_service import KayitService
from utils.yetki import mevcut_kullanici, rol_gerekli

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
_servis = AuthService()
_kayit_servisi = KayitService()


@auth_bp.post("/login")
def giris():
    veri = request.get_json(silent=True) or {}
    sonuc = _servis.giris(veri.get("kullanici_adi"), veri.get("parola"))
    return jsonify(sonuc)


@auth_bp.post("/kayit-kodu")
def kayit_kodu_iste():
    """Kayıt 1. adım (herkese açık): bilgileri doğrular, e-postaya 6 haneli kod gönderir.
    Gövde, /kayit ile aynıdır (kod hariç)."""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_kayit_servisi.kod_iste(veri))


@auth_bp.post("/kayit")
def kayit_ol():
    """Kayıt 2. adım (herkese açık). Gövde: ad, soyad, tc_pasaport_no, eposta, parola,
    kod (e-postaya gelen 6 haneli kod), telefon (isteğe bağlı), dogum_tarihi (isteğe bağlı, YYYY-AA-GG)"""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_kayit_servisi.misafir_kaydi(veri)), 201


@auth_bp.get("/me")
@rol_gerekli()
def ben():
    return jsonify(_servis.kimlik(mevcut_kullanici()["kullanici_id"]))

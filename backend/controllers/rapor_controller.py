"""Rapor uç noktaları."""
from flask import Blueprint, jsonify, request

from services.rapor_service import RaporService
from utils.yetki import rol_gerekli

rapor_bp = Blueprint("raporlar", __name__, url_prefix="/api/raporlar")
_servis = RaporService()


@rapor_bp.get("/aylik")
@rol_gerekli("yonetici")
def aylik_rapor():
    """Örnek: GET /api/raporlar/aylik?yil=2026&ay=11  (yalnızca yönetici)"""
    return jsonify(_servis.aylik(request.args))


@rapor_bp.get("/bugun-giris-cikis")
@rol_gerekli("resepsiyon", "yonetici")
def bugun_giris_cikis():
    """Bugün giriş ve çıkış yapacak misafirler (vw_bugun_giris_cikis)."""
    return jsonify(_servis.bugun_giris_cikis())


@rapor_bp.get("/oda-durum")
@rol_gerekli("resepsiyon", "yonetici")
def oda_durum():
    """Örnek: GET /api/raporlar/oda-durum?durum=temizlikte  (vw_oda_durum)"""
    return jsonify(_servis.oda_durum(request.args))

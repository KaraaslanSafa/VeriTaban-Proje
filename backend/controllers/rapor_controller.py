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

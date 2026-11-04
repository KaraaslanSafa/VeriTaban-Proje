"""Konaklama uç noktaları (check-in, check-out, liste). Tümü personele özeldir."""
from flask import Blueprint, jsonify, request

from services.konaklama_service import KonaklamaService
from utils.yetki import mevcut_kullanici, rol_gerekli

konaklama_bp = Blueprint("konaklamalar", __name__, url_prefix="/api/konaklamalar")
_servis = KonaklamaService()


@konaklama_bp.post("/checkin")
@rol_gerekli("resepsiyon", "yonetici")
def check_in():
    """Gövde (JSON): {"rezervasyon_id": 175}"""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_servis.check_in(mevcut_kullanici(), veri)), 201


@konaklama_bp.post("/<int:konaklama_id>/checkout")
@rol_gerekli("resepsiyon", "yonetici")
def check_out(konaklama_id):
    """Gövde (JSON): {"odeme_turu": "nakit"}  (demo için yönetici: "test_hata": 1)"""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_servis.check_out(mevcut_kullanici(), konaklama_id, veri))


@konaklama_bp.get("")
@rol_gerekli("resepsiyon", "yonetici")
def konaklamalar():
    """Örnek: GET /api/konaklamalar?durum=acik  (içerideki misafirler)"""
    return jsonify(_servis.listele(request.args))


@konaklama_bp.get("/<int:konaklama_id>")
@rol_gerekli("resepsiyon", "yonetici")
def konaklama_detay(konaklama_id):
    return jsonify(_servis.getir(konaklama_id))

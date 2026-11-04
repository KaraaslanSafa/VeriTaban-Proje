"""Konaklama hesabı ve ödeme uç noktaları. Personele özeldir."""
from flask import Blueprint, jsonify, request

from services.hesap_service import HesapService
from utils.yetki import rol_gerekli

hesap_bp = Blueprint("hesap", __name__, url_prefix="/api/konaklamalar")
_servis = HesapService()


@hesap_bp.get("/<int:konaklama_id>/hesap")
@rol_gerekli("resepsiyon", "yonetici")
def hesap(konaklama_id):
    """Oda tutarı + hizmet tutarı, ödenen ve kalan tutar."""
    return jsonify(_servis.hesap(konaklama_id))


@hesap_bp.post("/<int:konaklama_id>/odemeler")
@rol_gerekli("resepsiyon", "yonetici")
def odeme_ekle(konaklama_id):
    """Gövde (JSON): {"tutar": 500, "odeme_turu": "nakit"}"""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_servis.odeme_ekle(konaklama_id, veri)), 201


@hesap_bp.get("/<int:konaklama_id>/odemeler")
@rol_gerekli("resepsiyon", "yonetici")
def odemeleri_listele(konaklama_id):
    return jsonify(_servis.odemeleri_listele(konaklama_id))

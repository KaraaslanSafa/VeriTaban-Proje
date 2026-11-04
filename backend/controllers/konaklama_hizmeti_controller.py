"""Konaklamaya ek hizmet ekleme ve listeleme uç noktaları. Personele özeldir."""
from flask import Blueprint, jsonify, request

from services.konaklama_hizmeti_service import KonaklamaHizmetiService
from utils.yetki import rol_gerekli

konaklama_hizmeti_bp = Blueprint("konaklama_hizmetleri", __name__, url_prefix="/api/konaklamalar")
_servis = KonaklamaHizmetiService()


@konaklama_hizmeti_bp.post("/<int:konaklama_id>/hizmetler")
@rol_gerekli("resepsiyon", "yonetici")
def hizmet_ekle(konaklama_id):
    """Gövde (JSON): {"hizmet_id": 3, "adet": 2}"""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_servis.ekle(konaklama_id, veri)), 201


@konaklama_hizmeti_bp.get("/<int:konaklama_id>/hizmetler")
@rol_gerekli("resepsiyon", "yonetici")
def hizmetleri_listele(konaklama_id):
    return jsonify(_servis.listele(konaklama_id))

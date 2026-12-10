"""Misafirin kendi konaklamalarını görme uç noktaları. Yalnızca misafir rolü."""
from flask import Blueprint, jsonify, request

from services.misafir_konaklama_service import MisafirKonaklamaService
from utils.yetki import mevcut_kullanici, rol_gerekli

misafir_konaklama_bp = Blueprint("misafir_konaklamalari", __name__, url_prefix="/api/konaklamalar")
_servis = MisafirKonaklamaService()


@misafir_konaklama_bp.get("/benim")
@rol_gerekli("misafir")
def benim_konaklamalarim():
    """Örnek: GET /api/konaklamalar/benim?durum=kapali  (geçmiş konaklamalar)"""
    return jsonify(_servis.listele(mevcut_kullanici(), request.args))


@misafir_konaklama_bp.get("/benim/<int:konaklama_id>")
@rol_gerekli("misafir")
def benim_konaklama_detay(konaklama_id):
    """Konaklama, hesap özeti, hizmetler ve ödemeler."""
    return jsonify(_servis.detay(mevcut_kullanici(), konaklama_id))

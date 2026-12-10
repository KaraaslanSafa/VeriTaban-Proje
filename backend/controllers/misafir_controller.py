"""Misafir uç noktaları (arama, detay, ekleme). Personele özeldir."""
from flask import Blueprint, jsonify, request

from services.misafir_service import MisafirService
from utils.yetki import rol_gerekli

misafir_bp = Blueprint("misafirler", __name__, url_prefix="/api/misafirler")
_servis = MisafirService()


@misafir_bp.get("")
@rol_gerekli("resepsiyon", "yonetici")
def misafirler():
    """Örnek: GET /api/misafirler?ara=yılmaz"""
    return jsonify(_servis.listele(request.args))


@misafir_bp.get("/<int:misafir_id>")
@rol_gerekli("resepsiyon", "yonetici")
def misafir_detay(misafir_id):
    return jsonify(_servis.getir(misafir_id))


@misafir_bp.post("")
@rol_gerekli("resepsiyon", "yonetici")
def misafir_ekle():
    """Gövde (JSON): ad, soyad, tc_pasaport_no, eposta, telefon (ops.), dogum_tarihi (ops.)"""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_servis.ekle(veri)), 201

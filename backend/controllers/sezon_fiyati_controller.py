"""Sezon fiyatı uç noktaları."""
from flask import Blueprint, jsonify, request

from services.sezon_fiyati_service import SezonFiyatiService
from utils.istek import json_govde
from utils.yetki import rol_gerekli

sezon_fiyati_bp = Blueprint("sezon_fiyatlari", __name__, url_prefix="/api/sezon-fiyatlari")
_servis = SezonFiyatiService()


@sezon_fiyati_bp.get("")
@rol_gerekli("resepsiyon", "yonetici")
def sezonlar():
    """Örnek: GET /api/sezon-fiyatlari?tip_id=2"""
    return jsonify(_servis.listele(request.args))


@sezon_fiyati_bp.get("/<int:sezon_id>")
@rol_gerekli("resepsiyon", "yonetici")
def sezon_detay(sezon_id):
    return jsonify(_servis.getir(sezon_id).sozluk())


@sezon_fiyati_bp.post("")
@rol_gerekli("yonetici")
def sezon_ekle():
    """Gövde (JSON): {"tip_id": 2, "baslangic_tarihi": "2027-06-01",
    "bitis_tarihi": "2027-08-31", "gecelik_fiyat": 2400}"""
    return jsonify(_servis.ekle(json_govde())), 201


@sezon_fiyati_bp.put("/<int:sezon_id>")
@rol_gerekli("yonetici")
def sezon_guncelle(sezon_id):
    """Gönderilen alanlar güncellenir: tip_id, baslangic_tarihi, bitis_tarihi, gecelik_fiyat"""
    return jsonify(_servis.guncelle(sezon_id, json_govde()))


@sezon_fiyati_bp.delete("/<int:sezon_id>")
@rol_gerekli("yonetici")
def sezon_sil(sezon_id):
    return jsonify(_servis.sil(sezon_id))

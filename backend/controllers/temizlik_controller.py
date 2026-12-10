"""Temizlik uç noktaları. Personele özeldir."""
from flask import Blueprint, jsonify, request

from services.temizlik_service import TemizlikService
from utils.yetki import rol_gerekli

temizlik_bp = Blueprint("temizlik", __name__, url_prefix="/api/temizlik")
_servis = TemizlikService()


@temizlik_bp.get("")
@rol_gerekli("resepsiyon", "yonetici")
def temizlik_kayitlari():
    """Örnek: GET /api/temizlik?durum=bekliyor"""
    return jsonify(_servis.listele(request.args))


@temizlik_bp.get("/gorevliler")
@rol_gerekli("resepsiyon", "yonetici")
def gorevliler():
    """Temizlik atanabilecek kat görevlileri (personel_id bulmak için)."""
    return jsonify(_servis.gorevliler())


@temizlik_bp.post("/<int:temizlik_id>/tamamla")
@rol_gerekli("resepsiyon", "yonetici")
def temizlik_tamamla(temizlik_id):
    """Gövde (isteğe bağlı JSON): {"personel_id": 7}"""
    veri = request.get_json(silent=True)
    if not isinstance(veri, dict):
        veri = {}
    return jsonify(_servis.tamamla(temizlik_id, veri))

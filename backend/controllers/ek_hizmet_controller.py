"""Ek hizmet kataloğu uç noktaları."""
from flask import Blueprint, jsonify

from services.ek_hizmet_service import EkHizmetService
from utils.istek import json_govde
from utils.yetki import rol_gerekli

ek_hizmet_bp = Blueprint("ek_hizmetler", __name__, url_prefix="/api/ek-hizmetler")
_servis = EkHizmetService()


@ek_hizmet_bp.get("")
@rol_gerekli()  # giriş yapmış herkes fiyat listesini görebilir
def ek_hizmetler():
    return jsonify(_servis.listele())


@ek_hizmet_bp.post("")
@rol_gerekli("yonetici")
def ek_hizmet_ekle():
    """Gövde (JSON): {"hizmet_adi": "Spa", "birim_fiyat": 750}"""
    return jsonify(_servis.ekle(json_govde())), 201


@ek_hizmet_bp.put("/<int:hizmet_id>")
@rol_gerekli("yonetici")
def ek_hizmet_guncelle(hizmet_id):
    """Gönderilen alanlar güncellenir: hizmet_adi, birim_fiyat"""
    return jsonify(_servis.guncelle(hizmet_id, json_govde()))


@ek_hizmet_bp.delete("/<int:hizmet_id>")
@rol_gerekli("yonetici")
def ek_hizmet_sil(hizmet_id):
    return jsonify(_servis.sil(hizmet_id))

"""Oda tipi uç noktaları."""
from flask import Blueprint, jsonify

from services.oda_tipi_service import OdaTipiService
from utils.istek import json_govde
from utils.yetki import rol_gerekli

oda_tipi_bp = Blueprint("oda_tipleri", __name__, url_prefix="/api/oda-tipleri")
_servis = OdaTipiService()


@oda_tipi_bp.get("")
@rol_gerekli()  # giriş yapmış herkes görebilir (misafir arama ekranında tip seçecek)
def oda_tipleri():
    return jsonify(_servis.listele())


@oda_tipi_bp.get("/<int:tip_id>")
@rol_gerekli()
def oda_tipi_detay(tip_id):
    return jsonify(_servis.getir(tip_id))


@oda_tipi_bp.post("")
@rol_gerekli("yonetici")
def oda_tipi_ekle():
    """Gövde (JSON): {"tip_adi": "aile", "kapasite": 4, "temel_fiyat": 2200, "aciklama": "..."}"""
    return jsonify(_servis.ekle(json_govde())), 201


@oda_tipi_bp.put("/<int:tip_id>")
@rol_gerekli("yonetici")
def oda_tipi_guncelle(tip_id):
    """Gönderilen alanlar güncellenir: tip_adi, kapasite, aciklama, temel_fiyat"""
    return jsonify(_servis.guncelle(tip_id, json_govde()))


@oda_tipi_bp.delete("/<int:tip_id>")
@rol_gerekli("yonetici")
def oda_tipi_sil(tip_id):
    return jsonify(_servis.sil(tip_id))

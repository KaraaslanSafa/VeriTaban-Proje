"""Oda uç noktaları."""
from flask import Blueprint, jsonify, request

from services.oda_service import OdaService
from utils.istek import json_govde
from utils.yetki import rol_gerekli

oda_bp = Blueprint("odalar", __name__, url_prefix="/api/odalar")
_servis = OdaService()


@oda_bp.get("/bos")
@rol_gerekli()  # giriş yapmış herkes (misafir, resepsiyon, yönetici) arayabilir
def bos_odalar():
    """Örnek: GET /api/odalar/bos?giris=2026-11-23&cikis=2026-11-26&tip_id=2&kisi=2
    tip_id ve kisi isteğe bağlıdır."""
    sonuc = _servis.bos_odalari_ara(
        request.args.get("giris"),
        request.args.get("cikis"),
        request.args.get("tip_id"),
        request.args.get("kisi"),
    )
    return jsonify(sonuc)


@oda_bp.get("")
@rol_gerekli("resepsiyon", "yonetici")  # oda durumları personele özeldir
def odalar():
    """Örnek: GET /api/odalar?tip_id=2&durum=bos  (ikisi de isteğe bağlı)"""
    return jsonify(_servis.listele(request.args.get("tip_id"), request.args.get("durum")))


@oda_bp.get("/<int:oda_id>")
@rol_gerekli("resepsiyon", "yonetici")
def oda_detay(oda_id):
    return jsonify(_servis.getir(oda_id))


@oda_bp.post("")
@rol_gerekli("yonetici")
def oda_ekle():
    """Gövde (JSON): {"oda_no": "505", "kat": 5, "tip_id": 2, "durum": "bos"}  (durum isteğe bağlı)"""
    return jsonify(_servis.ekle(json_govde())), 201


@oda_bp.put("/<int:oda_id>")
@rol_gerekli("yonetici")
def oda_guncelle(oda_id):
    """Gönderilen alanlar güncellenir: oda_no, kat, tip_id, durum"""
    return jsonify(_servis.guncelle(oda_id, json_govde()))


@oda_bp.delete("/<int:oda_id>")
@rol_gerekli("yonetici")
def oda_sil(oda_id):
    return jsonify(_servis.sil(oda_id))

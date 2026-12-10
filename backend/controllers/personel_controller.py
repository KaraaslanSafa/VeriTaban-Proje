"""Personel yönetimi uç noktaları. Yalnızca yöneticiye özeldir."""
from flask import Blueprint, jsonify, request

from services.personel_service import PersonelService
from utils.istek import json_govde
from utils.yetki import mevcut_kullanici, rol_gerekli

personel_bp = Blueprint("personel", __name__, url_prefix="/api/personel")
_servis = PersonelService()


@personel_bp.get("")
@rol_gerekli("yonetici")
def personel_listesi():
    """Örnek: GET /api/personel?gorev=resepsiyon"""
    return jsonify(_servis.listele(request.args))


@personel_bp.get("/<int:personel_id>")
@rol_gerekli("yonetici")
def personel_detay(personel_id):
    return jsonify(_servis.getir(personel_id))


@personel_bp.post("")
@rol_gerekli("yonetici")
def personel_ekle():
    """Gövde (JSON): {"ad": "Ali", "soyad": "Kaya", "gorev": "resepsiyon",
    "eposta": "ali@otel.com", "parola": "Sifre1234"}  (eposta ve parola isteğe bağlı)"""
    return jsonify(_servis.ekle(json_govde())), 201


@personel_bp.put("/<int:personel_id>")
@rol_gerekli("yonetici")
def personel_guncelle(personel_id):
    """Gönderilen alanlar güncellenir: ad, soyad, gorev, ise_giris_tarihi"""
    return jsonify(_servis.guncelle(mevcut_kullanici(), personel_id, json_govde()))


@personel_bp.post("/<int:personel_id>/hesap")
@rol_gerekli("yonetici")
def personel_hesap_ekle(personel_id):
    """Hesabı olmayan personele giriş hesabı açar. Gövde: {"eposta": "...", "parola": "..."}"""
    return jsonify(_servis.hesap_ekle(personel_id, json_govde())), 201


@personel_bp.delete("/<int:personel_id>")
@rol_gerekli("yonetici")
def personel_sil(personel_id):
    return jsonify(_servis.sil(mevcut_kullanici(), personel_id))

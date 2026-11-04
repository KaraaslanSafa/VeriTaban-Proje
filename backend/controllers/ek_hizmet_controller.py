"""Ek hizmet kataloğu uç noktası."""
from flask import Blueprint, jsonify

from services.ek_hizmet_service import EkHizmetService
from utils.yetki import rol_gerekli

ek_hizmet_bp = Blueprint("ek_hizmetler", __name__, url_prefix="/api/ek-hizmetler")
_servis = EkHizmetService()


@ek_hizmet_bp.get("")
@rol_gerekli()  # giriş yapmış herkes fiyat listesini görebilir
def ek_hizmetler():
    return jsonify(_servis.listele())

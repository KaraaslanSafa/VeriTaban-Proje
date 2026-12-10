"""İşlem günlüğü uç noktası. Yalnızca yöneticiye özeldir."""
from flask import Blueprint, jsonify, request

from services.islem_log_service import IslemLogService
from utils.yetki import rol_gerekli

islem_log_bp = Blueprint("islem_loglari", __name__, url_prefix="/api/islem-loglari")
_servis = IslemLogService()


@islem_log_bp.get("")
@rol_gerekli("yonetici")
def islem_loglari():
    """Örnek: GET /api/islem-loglari?tablo=rezervasyon&islem=UPDATE&kayit_id=204"""
    return jsonify(_servis.listele(request.args))

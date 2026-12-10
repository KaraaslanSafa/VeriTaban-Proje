"""İstek gövdesiyle ilgili yardımcılar."""
from flask import request


def json_govde():
    """İstek gövdesindeki JSON nesnesini döndürür; yoksa ya da nesne değilse boş sözlük."""
    veri = request.get_json(silent=True)
    return veri if isinstance(veri, dict) else {}

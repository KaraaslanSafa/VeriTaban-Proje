"""E-posta gönderimi (SMTP). Ayarlar .env dosyasından gelir.

SMTP ayarı yoksa mail gönderilmez; içerik terminale yazılır (simülasyon). Böylece
ayar yapmadan da geliştirme ve test yapılabilir.
"""
import logging
import smtplib
import ssl
import threading
from email.message import EmailMessage
from email.utils import formataddr

from config import Config

kayit = logging.getLogger("eposta")


def gonder(alici, konu, metin, html=None):
    """Maili hemen gönderir. Başarısız olursa istisna fırlatır. Simülasyon modunda True döner."""
    if not Config.EPOSTA_AKTIF:
        print("\n--- E-POSTA (simülasyon: SMTP ayarı yok) ---\nKime : " + alici + "\nKonu : " + konu + "\n\n" + metin + "\n--------------------------------------------\n", flush=True)
        return True

    ileti = EmailMessage()
    ileti["Subject"] = konu
    ileti["From"] = formataddr((Config.SMTP_GONDEREN_ADI, Config.SMTP_USER))
    ileti["To"] = alici
    ileti.set_content(metin)
    if html:
        ileti.add_alternative(html, subtype="html")

    baglam = ssl.create_default_context()
    if Config.SMTP_PORT == 465:
        with smtplib.SMTP_SSL(Config.SMTP_HOST, Config.SMTP_PORT, timeout=20, context=baglam) as sunucu:
            sunucu.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
            sunucu.send_message(ileti)
    else:
        with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT, timeout=20) as sunucu:
            sunucu.starttls(context=baglam)
            sunucu.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
            sunucu.send_message(ileti)
    return True


def arka_planda_gonder(alici, konu, metin, html=None):
    """Maili ayrı bir iş parçacığında gönderir; hata olursa yalnızca loga yazar.
    İsteği bekletmemek ve mail sorunu yüzünden asıl işlemi bozmamak için kullanılır."""
    def is_():
        try:
            gonder(alici, konu, metin, html)
        except Exception as hata:  # noqa: BLE001
            kayit.error("E-posta gönderilemedi (%s): %s", alici, hata)
            print("E-posta gönderilemedi (" + alici + "): " + str(hata), flush=True)
    threading.Thread(target=is_, daemon=True).start()


def _kap(baslik, govde_html):
    return ('<div style="font-family:Arial,sans-serif;background:#f3f7fb;padding:24px">'
            '<div style="max-width:480px;margin:auto;background:#fff;border-radius:14px;padding:28px;border:1px solid #dfe8f1">'
            '<div style="font-weight:800;color:#2b7de0;font-size:18px;margin-bottom:14px">' + Config.SMTP_GONDEREN_ADI + "</div>"
            '<h2 style="margin:0 0 12px;color:#0f2740;font-size:20px">' + baslik + "</h2>" + govde_html + "</div></div>")


def dogrulama_maili(ad, kod, dakika):
    metin = (f"Merhaba {ad},\n\nKayıt doğrulama kodunuz: {kod}\n\n"
             f"Kod {dakika} dakika geçerlidir. Bu kaydı siz başlatmadıysanız bu maili yok sayabilirsiniz.\n")
    html = _kap("E-posta doğrulama kodu",
                f'<p style="color:#33485c">Merhaba {ad}, kaydınızı tamamlamak için bu kodu girin:</p>'
                f'<div style="font-size:34px;letter-spacing:8px;font-weight:800;color:#0f2740;background:#eef5fd;border-radius:10px;padding:14px;text-align:center">{kod}</div>'
                f'<p style="color:#6b7f92;font-size:13px">Kod {dakika} dakika geçerlidir. Bu kaydı siz başlatmadıysanız bu maili yok sayabilirsiniz.</p>')
    return "Doğrulama kodunuz: " + kod, metin, html


def rezervasyon_onay_maili(ad, r):
    """r: oda_no, giris, cikis, gece, kisi, tutar (biçimlenmiş metinler)."""
    metin = (f"Merhaba {ad},\n\nRezervasyonunuz onaylandı.\n\n"
             f"Oda: {r['oda_no']}\nGiriş: {r['giris']}\nÇıkış: {r['cikis']} ({r['gece']} gece)\nKişi: {r['kisi']}\n"
             f"Toplam tutar: {r['tutar']}\n\nSizi bekliyoruz.\n")
    satir = lambda a, b: f'<tr><td style="padding:6px 0;color:#6b7f92">{a}</td><td style="padding:6px 0;text-align:right;font-weight:700;color:#0f2740">{b}</td></tr>'
    html = _kap("Rezervasyonunuz onaylandı",
                f'<p style="color:#33485c">Merhaba {ad}, rezervasyonunuz onaylandı. Sizi bekliyoruz.</p>'
                '<table style="width:100%;border-collapse:collapse;border-top:1px solid #e3ebf3">'
                + satir("Oda", r["oda_no"]) + satir("Giriş", r["giris"]) + satir("Çıkış", r["cikis"] + f" ({r['gece']} gece)")
                + satir("Kişi sayısı", r["kisi"]) + satir("Toplam tutar", r["tutar"]) + "</table>")
    return "Rezervasyonunuz onaylandı (Oda " + str(r["oda_no"]) + ")", metin, html
